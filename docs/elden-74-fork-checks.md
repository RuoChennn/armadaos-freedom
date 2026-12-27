# TB322FC 7.4 未签名构建检查

检查对象为 [fork 构建 51983069569](https://github.com/RuoChennn/armadaos-freedom/actions/runs/51983069569) 的源码 `b80db7dc8f04d4fe44cc5d78f26e05f44216cdc9`，基于上游 #436 的 `a4d23e33`。以下检查在本地完成，不代表远端镜像已生成或已通过实机启动测试。

## 源码与启动配置

- 解析和编译两个独立工作目录选出的 kernel 内容哈希均为 `611f331b4a78f04125da44c46534f24f`。7.4 common 与 tb322fc 队列合计应用 187 个补丁，失败 0 个。
- arm64 defconfig 合并 armada-kernel.config.overrides、binder-7.4.config 和 tb322fc.config。使用 Rust 1.91、bindgen 0.71 和 LLVM 18 后，RUST 和 ANDROID_BINDER_IPC_RUST 均为 y。核对了四代配置要求的 8 个早期驱动对应的模块选项。
- 单独编译 qcom/sm8750-lenovo-elden.dtb。fdtget 读出型号 Lenovo Legion Y700 Gen4，compatible 依次为 lenovo,elden 和 qcom,sm8750。
- edl-devices.json 固定哈希的 5 个固件均匹配。仓库未直接提供 gen80000_aqe.fw，旧系统和先前试启动的 initramfs 均含 gen80000_aqe.fw.xz。仍需在本轮产物中确认。

## 本地回归

在 WSL 的仓库根目录执行下列测试。需要 dtc、fdtget、cpio、lsinitrd、btrfs-progs 及其依赖。特权环境通过 243 项，跳过的候选包重命名用例在非特权环境通过，共 244 项。

```bash
PYTHONPATH=tests python3 -B -m unittest \
  test_edl_boot_requirements test_initramfs_profile test_initramfs_requirement_failure \
  test_pr_offline_package test_edl_raw_package test_tb322fc_bluetooth \
  test_tb322fc_cdsp_prepare test_tb322fc_g9_profiles test_update_boot_payload \
  test_update_initramfs_contents test_edl_profile_producer test_pr_offline_ci \
  test_edl_device_config test_edl_build_scripts test_update_boot_dtb_errors \
  test_update_bootargs_bound
runuser -u nobody -- env PYTHONPATH=tests python3 -B -m unittest \
  test_edl_build_scripts.WrapperArgumentTests.test_runner_can_rename_the_pr_candidate_for_upload
```

## 独立回归与待验项

- 用修复提交 `60c6d510` 的 test_elden_haptics.py 检查本轮打完补丁的内核树。5a、5b 两个马达节点通过，驱动缺少 AW86937_CHIPID 识别分支。修复后的 EEVDF 和 Infinity 源码树均通过两项测试。本轮 fork 提交未包含此修复，振动功能待实测。
- 下载本次 Actions 产物后，核对 kernel-package.sha256 指向 7.4.0，检查实际 initramfs 的固件、模块和设备树，再核对未签名候选包的目标机型与源提交。签名、刷写、重启及休眠测试均不在本轮本地检查范围内。

## 四代平板只读对照

- 当前内核和唯一的模块目录均为 7.2.6。最近四次可查启动均为 7.2.6，pstore 为空，无法根据这些记录确认先前 7.4 卡在 Preparing Armada 的原因。
- 6-005a 与 6-005b 均报告 aw86937，绑定 aw86927-haptics 并注册两个输入设备。未实际触发振动。
- 实机 5 个指定固件哈希与仓库配置一致。gen80000_aqe.fw.xz 由 qcom-firmware-20261124-1.fc44.noarch 提供。
- SOCCP、CDSP 早期加载报 -2，随后均有启动成功日志。检查时 SOCCP、ADSP、CDSP 均为 running。唯一失败单元 rpm-ostree-countme.service 报网络请求失败。

## 2026-12-27 刷入四代单机镜像后的实测

- 实际系统 20261226.b80db7d，内核及模块目录均为 7.4.0。内核来源记录为 187 个补丁、1 个 DTB。systemd-analyze 合计 12.704 秒，包含内核、initrd 和用户空间，不含此前固件阶段。本轮确认一次成功启动，未进行三次冷启动。
- KMS 内屏 1904×3040、165 Hz，触控输入设备已枚举。Vulkan 枚举到 Adreno 830 和 Turnip，也有 llvmpipe。尚未运行固定渲染负载。Wi-Fi 已连接，hci0 和 Lenovo-Y700-Gen4 声卡已枚举。SOCCP、ADSP、CDSP 均 running。
- 5.4.8 原镜像的 6-005a、6-005b 均报 Unexpected CHIPID value 0x9370 和 ENODEV。两侧未绑定。固件 SHA256 为 84598d2a5130f7fe6bccba5cfbcafa1341d2d5bfe2f7d1361142cb78783ce79d。
- 此前修复构建的 aw86927.c 与 48752aef 打补丁后的源码一致。初次加载因 BTF 基准不同被拒，已自动恢复原模块。使用运行内核的 BTF 重新生成模块类型信息后，临时加载成功。两侧分别注册 event7、event8。通过 EV_FF 发送左 1、右 2、双侧 3 次，用户确认顺序和振动均正常。已释放测试效果，未写系统模块或启动分区，重启后需用包含修复的镜像复验。
- 5.4.7 原镜像 ADC 探测因通道 0x5e 返回 EINVAL。设备树 front_cam_ntc 使用 0x75e 和 qcom,adc5-gen4，相关控制器被 15 个板级温区引用。当前系统仍有 CPU、GPU、电池等温区。修复 e690d79e 恢复 0185，201 个补丁应用成功，主机检查以及 ADC、VADC、热监控三个 ARM64 对象交叉编译通过，DTB 与原版一致。仍需在新内核上检查 ADC 绑定、15 个温区及读数变化。
- 本轮未复测休眠，未推送修复或修改上游。
