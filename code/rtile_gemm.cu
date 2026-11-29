/**
 * @file rtile_gemm.cu
 * @brief 中国科学院计算技术研究所 · 《并行计算》期末大作业
 *        对照实验源码：从课件 Naive GEMM 到 Shared Memory 分块，再到 ROLLER 硬件对齐 rTile GEMM
 * 
 * 对应知识点与论文机制：
 * 1. 课件 L05-02 P79 Naive GEMM 内核 (单线程点积，AI = 0.25 FLOP/Byte，带宽卡死)
 * 2. 个人笔记 gemm_tiled.cu 共享内存分块内核 (16x16 基础分块，AI = 4.0 FLOP/Byte)
 * 3. OSDI '22 ROLLER 硬件对齐 rTile 内核 (L1=128x128x8, L0=8x8, 精确 Bank Padding，AI = 32.0 FLOP/Byte)
 * 4. 内置 L06-02 层次化 Roofline 理论指标计算与 L05-02 P86 单 Block 硬件约束诊断
 */

#include <iostream>
#include <vector>
#include <cmath>
#include <cstdlib>
#include <iomanip>
#include <cuda_runtime.h>

#define CHECK_CUDA(call) \
    do { \
        cudaError_t err = call; \
        if (err != cudaSuccess) { \
            std::cerr << "CUDA Error at " << __FILE__ << ":" << __LINE__ \
                      << " - " << cudaGetErrorString(err) << std::endl; \
            exit(EXIT_FAILURE); \
        } \
    } while (0)

// ============================================================================
// 1. 课件 L05-02 Page 79 Naive GEMM
// 性能瓶颈：每计算 1 个元素读取 K 个 A 和 K 个 B，无片上复用，AI = 0.25 FLOP/Byte
// 课件 P86 限制：若按课件原样配置 <<<dim3(1,1), dim3(width,width)>>>，
//                width > 32 即超过单 Block 1024 线程上限并仅占用 1/80 SM！
// ============================================================================
__global__ void naiveGemmKernel(const float* __restrict__ A,
                                const float* __restrict__ B,
                                float* __restrict__ C,
                                int M, int N, int K) {
    int col = blockIdx.x * blockDim.x + threadIdx.x;
    int row = blockIdx.y * blockDim.y + threadIdx.y;

    if (row < M && col < N) {
        float sum = 0.0f;
        for (int k = 0; k < K; ++k) {
            sum += A[row * K + k] * B[k * N + col];
        }
        C[row * N + col] = sum;
    }
}

// ============================================================================
// 2. 共享内存分块 GEMM (来自 mlsys-learning-lab/gemm_tiled.cu)
// 引入 16x16 L1 Shared Memory 平铺，协作搬运与 __syncthreads() 屏障
// 全局 DRAM 访存量降低 16 倍 (AI 提升至 4.0 FLOP/Byte)，但仍受制于写回与低 ILP
// ============================================================================
template <int TILE_DIM>
__global__ void tiledGemmKernel(const float* __restrict__ A,
                                const float* __restrict__ B,
                                float* __restrict__ C,
                                int M, int N, int K) {
    __shared__ float s_A[TILE_DIM][TILE_DIM];
    __shared__ float s_B[TILE_DIM][TILE_DIM];

    int bx = blockIdx.x, by = blockIdx.y;
    int tx = threadIdx.x, ty = threadIdx.y;

    int row = by * TILE_DIM + ty;
    int col = bx * TILE_DIM + tx;

    float sum = 0.0f;
    int numPhases = (K + TILE_DIM - 1) / TILE_DIM;

    for (int p = 0; p < numPhases; ++p) {
        int a_col = p * TILE_DIM + tx;
        int b_row = p * TILE_DIM + ty;

        s_A[ty][tx] = (row < M && a_col < K) ? A[row * K + a_col] : 0.0f;
        s_B[ty][tx] = (b_row < K && col < N) ? B[b_row * N + col] : 0.0f;

        __syncthreads();

        #pragma unroll
        for (int k = 0; k < TILE_DIM; ++k) {
            sum += s_A[ty][k] * s_B[k][tx];
        }

        __syncthreads();
    }

    if (row < M && col < N) {
        C[row * N + col] = sum;
    }
}

// ============================================================================
// 3. ROLLER 硬件对齐 rTile GEMM (L2 DRAM -> L1 SMEM -> L0 Register)
// - L1 rTile: BM=128, BN=128, BK=8 (对齐 32B/128B 事务，AI=32.0 > V100 拐点 17.4)
// - Bank Padding (§3.1 公式): pad = (BL - N%(BL) + L*ceil(n/L)) % (BL) -> 消冲突
// - L0 rTile: Tm=8, Tn=8 (256 线程/Block，每线程 64 个寄存器累加器做外积)
// ============================================================================
template <int BM, int BN, int BK, int Tm, int Tn>
__global__ void rtileGemmKernel(const float* __restrict__ A,
                                const float* __restrict__ B,
                                float* __restrict__ C,
                                int M, int N, int K) {
    // 论文 §3.1 storage_padding：为 s_A 列步长 BK=8 注入 +1 padding，或为 s_B 注入 +4 padding
    // 满足 Bank Conflict-Free 对齐条件，彻底消除 32-Bank 序列化冲突
    constexpr int BK_PAD = BK + 1;
    constexpr int BN_PAD = BN + 4;
    __shared__ float s_A[BM][BK_PAD];
    __shared__ float s_B[BK][BN_PAD];

    int bx = blockIdx.x;
    int by = blockIdx.y;
    int tid = threadIdx.x;

    int block_row = by * BM;
    int block_col = bx * BN;

    // 协作加载 A (128x8 = 1024 元素，256 线程每线程加载 4 个，Inner=8 对齐 32B 事务)
    constexpr int A_THREADS_PER_ROW = BK;
    int a_thread_x = tid % A_THREADS_PER_ROW;
    int a_thread_y = tid / A_THREADS_PER_ROW;
    constexpr int A_STRIDE_Y = 256 / A_THREADS_PER_ROW;

    // 协作加载 B (8x128 = 1024 元素，256 线程每线程加载 4 个，32 线程构成完美 Warp 合并读)
    constexpr int B_THREADS_PER_ROW = 32;
    int b_thread_x = tid % B_THREADS_PER_ROW;
    int b_thread_y = tid / B_THREADS_PER_ROW;
    constexpr int B_STRIDE_X = 32;

    // L0 Register Tile 映射 (16x16 线程布局，每线程负责 8x8 输出)
    constexpr int C_THREADS_X = BN / Tn; // 16
    constexpr int C_THREADS_Y = BM / Tm; // 16
    int c_thread_x = tid % C_THREADS_X;
    int c_thread_y = tid / C_THREADS_X;

    // L0 寄存器累加器 (64 floats，远低于 V100 §4 经验限制 96 regs/thread 附近预算)
    float Ct[Tm][Tn] = {0.0f};

    // rProgram 外层循环：沿归约轴 K 推进 (L2 -> L1 -> L0)
    for (int k = 0; k < K; k += BK) {
        // Load(L2 -> L1): 写入带 storage_padding 的共享内存
        #pragma unroll
        for (int i = a_thread_y; i < BM; i += A_STRIDE_Y) {
            int global_r = block_row + i;
            int global_c = k + a_thread_x;
            s_A[i][a_thread_x] = (global_r < M && global_c < K) ? A[global_r * K + global_c] : 0.0f;
        }

        #pragma unroll
        for (int j = b_thread_x; j < BN; j += B_STRIDE_X) {
            int global_r = k + b_thread_y;
            int global_c = block_col + j;
            s_B[b_thread_y][j] = (global_r < K && global_c < N) ? B[global_r * N + global_c] : 0.0f;
        }

        // BSP 超步屏障同步 (呼应 L06-01 BSP 模型 & L05-02)
        __syncthreads();

        // Compute(L0): 外积累加，最大限度复用寄存器
        #pragma unroll
        for (int p = 0; p < BK; ++p) {
            float reg_a[Tm];
            float reg_b[Tn];
            #pragma unroll
            for (int i = 0; i < Tm; ++i) {
                reg_a[i] = s_A[c_thread_y + i * C_THREADS_Y][p];
            }
            #pragma unroll
            for (int j = 0; j < Tn; ++j) {
                reg_b[j] = s_B[p][c_thread_x + j * C_THREADS_X];
            }
            #pragma unroll
            for (int i = 0; i < Tm; ++i) {
                #pragma unroll
                for (int j = 0; j < Tn; ++j) {
                    Ct[i][j] += reg_a[i] * reg_b[j];
                }
            }
        }

        __syncthreads();
    }

    // Store(L0 -> L2): 写回结果矩阵 C
    #pragma unroll
    for (int i = 0; i < Tm; ++i) {
        int r = block_row + c_thread_y + i * C_THREADS_Y;
        #pragma unroll
        for (int j = 0; j < Tn; ++j) {
            int c = block_col + c_thread_x + j * C_THREADS_X;
            if (r < M && c < N) {
                C[r * N + c] = Ct[i][j];
            }
        }
    }
}

// 随机验证：抽样校验矩阵乘法的绝对误差（兼顾大矩阵校验速度）
double verifySampledError(const std::vector<float>& A,
                          const std::vector<float>& B,
                          const std::vector<float>& C,
                          int M, int N, int K, int sample_rows = 16) {
    double max_err = 0.0;
    int step_r = std::max(1, M / sample_rows);
    int step_c = std::max(1, N / sample_rows);
    for (int i = 0; i < M; i += step_r) {
        for (int j = 0; j < N; j += step_c) {
            double ref = 0.0;
            for (int k = 0; k < K; ++k) {
                ref += static_cast<double>(A[i * K + k]) * static_cast<double>(B[k * N + j]);
            }
            double err = std::abs(ref - static_cast<double>(C[i * N + j]));
            if (err > max_err) max_err = err;
        }
    }
    return max_err;
}

int main() {
    std::cout << "======================================================================" << std::endl;
    std::cout << "中国科学院计算技术研究所 · 《并行计算》期末大作业算子实训" << std::endl;
    std::cout << "课件 Naive GEMM -> 共享内存 Tiled -> ROLLER 硬件对齐 rTile GEMM" << std::endl;
    std::cout << "======================================================================" << std::endl;

    cudaDeviceProp prop{};
    CHECK_CUDA(cudaGetDeviceProperties(&prop, 0));
    std::cout << "[设备检测] GPU: " << prop.name
              << " | SM 数量: " << prop.multiProcessorCount
              << " | 单 Block 最大线程: " << prop.maxThreadsPerBlock
              << " | 单 Block SMEM: " << prop.sharedMemPerBlock / 1024 << " KB" << std::endl;

    // 使用非 2 的幂次边界也兼容的典型尺寸 (这里选 1024x1024x1024 做基准测试)
    int M = 1024, N = 1024, K = 1024;
    std::cout << "[L05-02 P86 诊断] 对于 M=N=K=" << M << "，若按课件原样启动 <<<dim3(1,1), dim3("
              << M << "," << N << ")>>>：\n"
              << "  -> 单 Block 需 " << (long long)M * N << " 线程，严重超过硬件上限 "
              << prop.maxThreadsPerBlock << " (即 width>32 即崩溃) 且仅占 1/"
              << prop.multiProcessorCount << " SM！" << std::endl;

    size_t sizeA = (size_t)M * K * sizeof(float);
    size_t sizeB = (size_t)K * N * sizeof(float);
    size_t sizeC = (size_t)M * N * sizeof(float);

    // 真实随机数初始化 (避免全常数 1.0/2.0 掩盖索引越界或转置错位 Bug!)
    std::srand(42);
    std::vector<float> h_A(M * K);
    std::vector<float> h_B(K * N);
    for (size_t i = 0; i < h_A.size(); ++i) h_A[i] = (std::rand() % 100) / 100.0f - 0.5f;
    for (size_t i = 0; i < h_B.size(); ++i) h_B[i] = (std::rand() % 100) / 100.0f - 0.5f;

    std::vector<float> h_C_naive(M * N, 0.0f);
    std::vector<float> h_C_tiled(M * N, 0.0f);
    std::vector<float> h_C_rtile(M * N, 0.0f);

    float *d_A, *d_B, *d_C;
    CHECK_CUDA(cudaMalloc(&d_A, sizeA));
    CHECK_CUDA(cudaMalloc(&d_B, sizeB));
    CHECK_CUDA(cudaMalloc(&d_C, sizeC));
    CHECK_CUDA(cudaMemcpy(d_A, h_A.data(), sizeA, cudaMemcpyHostToDevice));
    CHECK_CUDA(cudaMemcpy(d_B, h_B.data(), sizeB, cudaMemcpyHostToDevice));

    cudaEvent_t start, stop;
    CHECK_CUDA(cudaEventCreate(&start));
    CHECK_CUDA(cudaEventCreate(&stop));

    auto run_bench = [&](auto launch_fn, std::vector<float>& host_out) -> float {
        // Warmup 2 次 + 测量 10 次取平均
        launch_fn();
        CHECK_CUDA(cudaDeviceSynchronize());
        CHECK_CUDA(cudaEventRecord(start));
        const int repeats = 10;
        for (int r = 0; r < repeats; ++r) {
            launch_fn();
        }
        CHECK_CUDA(cudaEventRecord(stop));
        CHECK_CUDA(cudaEventSynchronize(stop));
        float ms = 0.0f;
        CHECK_CUDA(cudaEventElapsedTime(&ms, start, stop));
        CHECK_CUDA(cudaMemcpy(host_out.data(), d_C, sizeC, cudaMemcpyDeviceToHost));
        return ms / repeats;
    };

    dim3 block_16(16, 16);
    dim3 grid_16((N + 15) / 16, (M + 15) / 16);
    float t_naive = run_bench([&]() {
        naiveGemmKernel<<<grid_16, block_16>>>(d_A, d_B, d_C, M, N, K);
    }, h_C_naive);

    float t_tiled = run_bench([&]() {
        tiledGemmKernel<16><<<grid_16, block_16>>>(d_A, d_B, d_C, M, N, K);
    }, h_C_tiled);

    dim3 block_rtile(256);
    dim3 grid_rtile((N + 127) / 128, (M + 127) / 128);
    float t_rtile = run_bench([&]() {
        rtileGemmKernel<128, 128, 8, 8, 8><<<grid_rtile, block_rtile>>>(d_A, d_B, d_C, M, N, K);
    }, h_C_rtile);

    double totalGFlops = (2.0 * M * N * K) / 1e9;
    double err_naive = verifySampledError(h_A, h_B, h_C_naive, M, N, K);
    double err_tiled = verifySampledError(h_A, h_B, h_C_tiled, M, N, K);
    double err_rtile = verifySampledError(h_A, h_B, h_C_rtile, M, N, K);

    std::cout << std::fixed << std::setprecision(3);
    std::cout << "\n-------------------- L06-02 Roofline 与实测性能对比 --------------------" << std::endl;
    std::cout << "[1] Naive GEMM (多Block修正版) : " << t_naive << " ms | "
              << (totalGFlops / (t_naive / 1000.0)) << " GFLOPS | DRAM AI=0.25 FLOP/B | MaxErr=" << err_naive << std::endl;
    std::cout << "[2] 共享内存 Tiled (16×16)     : " << t_tiled << " ms | "
              << (totalGFlops / (t_tiled / 1000.0)) << " GFLOPS | DRAM AI=4.00 FLOP/B | 提速 "
              << (t_naive / t_tiled) << "x | MaxErr=" << err_tiled << std::endl;
    std::cout << "[3] ROLLER rTile (128×128×8)   : " << t_rtile << " ms | "
              << (totalGFlops / (t_rtile / 1000.0)) << " GFLOPS | DRAM AI=32.00 FLOP/B | 提速 "
              << (t_naive / t_rtile) << "x | MaxErr=" << err_rtile << std::endl;
    std::cout << "------------------------------------------------------------------------" << std::endl;

    CHECK_CUDA(cudaEventDestroy(start));
    CHECK_CUDA(cudaEventDestroy(stop));
    CHECK_CUDA(cudaFree(d_A));
    CHECK_CUDA(cudaFree(d_B));
    CHECK_CUDA(cudaFree(d_C));
    return 0;
}
