# Phase 1 实验顺序

从干净的 63c74a4 建立本地 feature branch。官方 GPU 验证入口通过 manifest 导入 spec 并调用 check()。四个 spec 直接使用 CUDA 完成同步，回归测试也直接在 CUDA 创建 tensor。先以显式设备适配器贯通四个 spec，再以原始 sum 为对照，逐项验证 2、4、8 行分块的尾行、dtype 和 stride。候选正确后再做三个独立进程的交错测量。保留一行实现作为默认回退。
