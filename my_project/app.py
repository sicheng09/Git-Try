import torch
print(f"CUDA 是否可用: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"正在使用的显卡: {torch.cuda.get_device_name(0)}")