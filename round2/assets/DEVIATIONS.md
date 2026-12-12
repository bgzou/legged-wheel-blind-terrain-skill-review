# DEVIATIONS · 合同偏离记录

> 只有 Codex 写；每条给：编号 / 涉及章节 / 现象 / 为什么必须偏离 / 影响面 / 建议动作。

## DEV-006 · 2026-12-12 03:41 · 夜班 PPO ABI 兼容修复（执行方自决）
- 涉及：V2 D8.7，RSL-RL 5.5.1 原生 Runner。
- 首次1-iteration smoke在构建MLP时失败：unexpected keyword stochastic；未更新、未落checkpoint。入口失败计数1/2。
- 根因：安装版Isaac Lab configclass无条件替换自定义to_dict，M0中定义的清理方法没有实际生效；序列化仍包含旧stochastic/init_noise_std等字段。
- 执行前记录：改成配置类外的native_runner_dict适配函数，训练和评测显式调用；用安装版构造函数签名绑定检查MLP/Gaussian/PPO参数后再进行唯一剩余PPO smoke。网络/动作/观测合同不变。不修改安装目录，不以ABI检查冒充PPO smoke。
- 裁决：属于API兼容bug，按夜班授权自行修复；第二次smoke若仍失败则停止并交棒，不再试第三次。

## DEV-007 · 2026-12-12 · M2 前修正坡的起点/方向语义（执行方自决）
- 涉及：V2 D5 七类地形与D7的up/down独立评测。
- 现象：M0使用的内置pyramid slope把机器人生成在中心平台；名为slope_up的山丘从中心出发实际先下坡，反之亦然。M0几何剖面可复现，不可仅按配置名给上/下坡成绩。
- 执行前记录：M2将使用自建直线坡：8m tile内2m入口平台、4m坡、2m出口平台；rise/run=0–0.30，机器人从入口平台生成；up在+X递增，down在+X递减。不加入Actor地形标记，不改command语义/观测/动作合同。
- 验证：M2前重做坡剖面与环境reset；heldout以+X出口平台完成和实际几何判任务成功。训练仍保留±vx范围，评测单独固定前进穿越。M0原证据不覆盖。

## DEV-008 · 2026-12-12 04:11 · M2 数值异常，触发用户停止条件
- 现场：night_M2_1000 已完成5次PPO更新，随后在第6次更新内部采样报 normal expects all elements of std >=0；进程已退出。没有重起M2、没有进入M3。
- 已核事实：安装版GaussianDistribution.update先把std clamp到[1e-6,1e6]；有限负std不能解释报错，按NaN污染停止。最后保存model_0权重及std仍有限（min .07485 / max .28754）；出错minibatch未保存，具体首个坏张量尚不确定。
- 静态反例：scripts/diagnose_nonfinite.py（CPU、无仿真步进/无PPO）实证：ray hit z全部Inf时，base_height奖励产生Inf；low_clearance虽为True，仍会先累计Inf奖励；原生check_nan只查NaN，允许Inf奖励进入PPO。
- 主要嫌疑：新坡入口在tile边缘，训练允许负vx，第一行可能越出无border的全局mesh，触发无有效扫描。此链条尚未复现具体失败帧，不能写成已证明因果。
- 裁决：按用户明确的数值异常停止规则结束训练，写诊断/夜报；不通过夹紧std或静默补高度来继续凑门。下一棒先统一有限地面定义、显式invalid-surface失败、增加Inf/梯度捕获，再另开新attempt验证。
> DSH 裁决后把结论写进 REVISIONS.md。

## DEV-001 · 2026-12-12 Codex · V1 残留与运行入口
- 涉及：TASKS T02/T05/T07/T08/T12、G2 示例；V2 D3/D4/D5/D8、AGENTS §5。
- 现象：任务表仍要求 source/as2w_blind、EMA 0.60、楼梯专项 shaping、12 行、六件套；与唯一有效 V2 的 source/as2w_rl、5/15 Hz、26 项无专项奖励、10 行及协议八件套冲突。
- 执行：保持合同不变，按 V2 与八件套执行；TASKS 状态备注说明上述替代。G2 的裸 gym.make 需先启动 Isaac Sim AppLauncher 并传 cfg，任务注册检查可在普通 Python 完成。
- 影响：不继承旧策略/动作/奖励；M0 无正式训练，reward 曲线仅标作 smoke reward，D7 训练策略指标标为未评测，不能虚填通过。
- 建议 DSH：修订任务表的历史验收文本；审核真实运行证据后裁决。

## DEV-002 · 2026-12-12 Codex · bin/py 只验证了 torch，未能启动 Kit
- 涉及：V2 D9.1、G2/G3。
- 实测：全局 bin/py 下 AppLauncher 报 Isaac Sim not installed/not found on PYTHONPATH；现有 wrapper 没有 source /isaac-sim/setup_python_env.sh。
- 执行前记录：只在独立项目建立 bin/py wrapper，source 官方 setup_python_env.sh，并保留现有 libpython 优先路径；不修改全局 bin、Isaac Lab 或旧工程。
- 影响：本任务运行环境修复，依赖包不重装。失败日志保留 outputs/logs/convert_asset.log。
- 03:17 补充：DR 惯量正定检查调用 CUDA eigvalsh 时 dlopen 找不到已安装的 libtorch_cuda_linalg.so；ldd 证实文件和依赖存在。继续仅在项目 wrapper 的 LD_LIBRARY_PATH 加入当前 venv 的 torch/lib，保持 Isaac libpython 优先；不重装包，不跳过正定断言。

## DEV-003 · 2026-12-12 03:01 Codex · 轮向测试须隔离负载运动
- 涉及：V2 D9.3 逐轮符号确认。
- 实测：首次 1-env 已完成 500 步，单轮贴地脉冲的 RL 负向测试测得 +0.309 rad/s；单轮接地带动机身与其余轮运动，弱速度 servo 的负载跟踪不能当关节轴向判据。
- 执行前记录：轮符号测试改为 reset 后抬高机身，在无接触的自由落体短窗分别给四轮正/负脉冲，检查实测关节速度符号及世界转轴×up 的正向滚动切向。另保留地面四轮滚动验证与原失败日志；不调整 wheel Kd 或符号去凑结果。
- 影响：仅使符号辨识隔离运动负载；轮地承载跟踪性能仍需 M1 验证，硬件编号映射仍待部署方提供。

## DEV-004 · 2026-12-12 Codex · motor strength 与 URDF 硬上限
- 涉及：V2 D3.6/D6.1。
- 矛盾：motor strength ±5/10% 若直接提高 solver effort，会超过 D3.6 指定的 URDF effort 硬约束。
- 执行前记录：工程初版保留 URDF 硬上限，只做相应幅度的 motor derating（强度抽样上半部在 1 截断）；不提高 60/60/90/15 N·m。
- 影响：DR 分布为单侧降额，M0 DR 全关；需 DSH 裁决后再启用正式训练。

## DEV-005 · 2026-12-12 Codex · 内置地形名不等于合同几何
- 涉及：V2 D5.1/D5.2/D8.4。
- 实测：可视化发现 MeshRandomGridTerrainCfg 会生成正负格点（含坑）；HfRandomUniformTerrainCfg 的 (.02,.05) 直接表示正高度区间，不是 ± 幅度。名字不足以保证合同的箱体与正负粗糙地形。
- 执行前记录：箱体换成本项目的正高度 0.03–0.12 m mesh 随机箱体，中央保留 2.5 m 平台；rough wrapper 按 difficulty 设 ±(0.02+0.03*difficulty) m，再调用安装版 heightfield 生成函数。直线楼梯已经独立实现，不沿用金字塔楼梯。
- 影响：实现纠正到 V2 语义，不改变七类地形比例、动作/观测合同；新几何与 runtime 证据重新生成，原失败/调试 run 不删除。

## DEV-009 · 2026-12-12 07:34 · 用户要求继续自主诊断与修复验证（执行前记录）
- 原M2 run仍停止并保留；不以停止训练为理由停止工程排查。重新CLAIM同一独立仓库，不触碰旧project。
- 先执行原M2配置、M1 best/本次M2有限checkpoint的无梯度rollout；在reward计算时截获首个非有限项和reset前root/ray/action/terrain/command，验证边界假说。
- 若动态证据确认，统一有效ray地面定义：部分miss忽略无效ray，全部无效显式失败，base_height项给有限中性值并保留原termination代价；Critic缺测仍为现有clip哨兵，不加模式位/不改尺寸。新增独立invalid_surface终止属于明确环境失败，不把扫描缺失算成功。
- 加每步isfinite和optimizer step前梯度/参数检查，保存首坏张量，不修改安装目录、不改变lr/门/网络。
- 先以边界注入、真实rollout验证修复，禁止静默nan_to_num掩盖机器人状态非有限；不覆盖旧验收包。是否恢复PPO依据证据与时间预算决定，当前仅诊断。

### DEV-009 动态结果 / 采用的修复
- step123/env1819：90/187有效ray，root=-40.010845/60.022873/.328809；原median Inf导致高度奖励非有限，已保存reset前NPZ。与最初“全部miss”猜想不同，少于半数有效已足够触发。
- 已采用有效ray nanmedian；全miss显式失败；增加有限值/optimizer pre-step guard。真实坏帧、全miss、NaN梯度拦截通过，2048env×400step含强制越界通过。
- 验证已充分，不继续扩大。按D9进行唯一≤400it修复后PPO尝试，截止07:53；任何数值异常立即停止。

### DEV-009 完成结果（08:00）
- 唯一恢复尝试morning_M2_repair400实做371/400it，07:53按预算停止，保存checkpoint_stop；全程无数值异常，原run仍冻结。
- model350完整240episode heldout：flat保留、rough44/48、boxes1/48、up0/48、down48/48；M2 FAIL，未开M3。新证据M2_repair400，原M2失败包不覆盖。
- 原入口截止文字固定07:30导致stop_reason误标签，真实CLI/停止时间均07:53；未来入口已按CLI打印。仅日志文字修复，不改变本次停止规则。

## DEV-010 · 08:00 · 课程实现差异已发现，尚未修改
- 涉及V2 D5.3；训练末mean_level=.3208、33格冻结；箱体能力与上坡完成不足。
- 代码额外要求窗口rate≥.8才允许成功个体按4m升级，并把rate<.8当作没有提升。V2 D5.3没有这个额外升级门，且有提升但未到80%仍被误冻结。
- 本棒仅诊断、记录后续方案，不追加PPO/不改课程门。下一棒按合同个体升级/完整episode统计/三个窗口无提升修正；先核对低速/转向命令下4m净距离可达性，heldout门不变。具体证据与执行顺序见implementation/docs/M2_NEXT_STRATEGY.md。

### DEV-010 执行前补充 · 2026-12-12T08:23:20.820710+08:00
用户明确授权修复课程并恢复M2，自判推进；旧夜班截止和唯一数值重试限制不作为本次新授权的阻塞。
- 保留4m且无失败的个体升级、每terrain-level至少128完整episode样本。移除窗口80%升级和50%整体降级门；完成warmup后每个完成episode都可按自身结果更新，而不是每128个只更新末批。
- 窗口至少128episode；成功率创该格历史新高或本窗确有个体升级均算实际进展；首次窗口建立基线，不记停滞；连续3窗既无成功率提升又无升级才冻结两向课程。仍持续记录，只有后续实测提升才解冻，不用iteration计数解冻。
- 降级为失败或实际净位移不足本episode累计指令平移路程的一半（无指令路程时不以距离降级）；指令路程按50Hz动作处理前采样累计，避免仅用最后指令×20s误判。4m净位移仍为相对episode起点的平面直线距离；保持指令语义不变。
- 记录每格样本/成功/升级/短路程/指令路程、每窗口前后成功率/冻结原因。CPU针对性案例通过后直接恢复2048env真实PPO，不重复M0/数值复现。
- 从morning_M2_repair400/checkpoint_stop.pt（label370）续，完成原1000次M2预算的剩余629次，stage门不改。新run与证据路径，不覆盖旧attempt。数值异常仍立即停该run并诊断；连续2小时无进展交棒。

## DEV-011 · 2026-12-12T08:52:18.187077+08:00 · M2未过后的单变量命令采样诊断（执行前记录）
- DEV-010已通过6个CPU案例与629次真实PPO，接原371次=1000次；代码修复不等于能力过门。model950三seed rough0/48、boxes0/48、up0/48，明显停滞，flat仍保留。
- 课程日志：202完整窗口、452次升级请求、6格真实停滞冻结；大量窗口累计指令路程约4–5m但净位移约1–2m。统一base-frame转向/10s重采样让净距离课程有较少直行机会；此为待验证假设，不声称已证明全部退化原因。
- 按V2 D9.7最小修改及D9.9命令饱和回退，回本次M1 best（SHA 6b9961686806089193e81f194173210bfa46bd881076d971172f39068bc2958b）。这次仅改全地形统一wz采样幅度.60→.15；vx±.50/vy±.15、10s重采样、10%站立、3D语义、reward/DR/网络/PPO/动作/滤波/地形比例均保持。不加入模式位，不改变正式评测命令。
- 有界一次day_M2_yaw400：2048env、seed601、400it，从M1 best起，保留DEV-010和数值修复；当前用户明确要求自主推进，此为AGENTS4.2允许的单变量≤400it诊断，不等待确认。
- 只评测最终model399一次（3seed×五地形×16episode），原80%成功率/速度/卡滞/饱和门与flat保留门完全不变。过门直接M3；若仍不过，本次不再追加PPO尝试，基于已有证据报告需要讨论的整体训练方案。

## DEV-012 · 2026-12-12 09:05 · 修正汇总字段语义及补全D7.2派生指标（执行前记录）
- 发现旧aggregate eval_summary顶层success_rate仍为无物理失败比例；M2/M3实际任务完成率已正确用于per-terrain gate，PASS判门没有用错。新包顶层success_rate改为实际任务完成率，另保留no_failure_rate。旧证据冻结，并在日报解释旧字段，不能据它声称M2通过。
- 从同一批现有轨迹直接补combined tilt超20/80度时长、逐轮离地累计/最长连续时长；不添加仿真/不重复评测，不改变任何gate阈值或valid窗口。
- 该改动只修报表语义/补合同指标，不改变训练参数、轨迹采集或正式判门，当前DEV-011仍为唯一采样变量试验。

## DEV-013 · 2026-12-12 09:15 · 准备技能优先方案，尚未启用/训练
- 课程代码修复后原1000it预算、唯一400it单变量诊断均已完成，M2仍未过，不能进M3。问题转为运动技能/稳态停滞与随机化组织，需要大颗粒度方案讨论，不继续第三个PPO试跑。
- 先备好可审查的opt-in --dr-profile skill：复用已跑通M1的小幅DR配置于M2几何；默认contract路径完全不变。未调用skill进行训练，不影响本轮数据。
- 方案M2-SKILL-FIRST-v1.md：本次M1 best→M2小DR技能训练800it@2048，恢复推荐完整cmd范围±.5/±.15/±.6，原地形/reward/PPO/观测/动作/正式门不变。该方案开启新预算，须先讨论训练组织；本棒仅把代码入口/参数/验收/停止条件准备成可审查内容。

### DEV-010/011 完成结果 · 2026-12-12T09:18:07.716753+08:00
DEV-010六案例通过，真实629更新、202窗口有低率升级和真实冻结；原预算1000补完。DEV-011唯一400it诊断完成，143窗口、1453升级请求、无冻结；两轮无数值异常。最终M2_yaw400：rough43.75%、boxes2.08%、up0%、down100%，flat保留，M2 FAIL，不进入M3，不追加第三个PPO试跑。新skill方案未启用，等待训练组织讨论。

### DEV-013 用户批准并执行 · 2026-12-12T09:54:02.784195+08:00
用户已批准技能优先方案，记录R-002；当前启动day_M2_skill800，新预算800it@2048，从本次M1 best起。默认contract代码路径保持，当前显式skill；原正式门不变，过门直接M3，无审批等待。

## DEV-014 · 2026-12-12T10:26:25.356138+08:00 · 腿探索初始化有界诊断
# R-002失败后的唯一有界诊断：腿探索初始化 · 2026-12-12T10:26:25.356138+08:00

## 依据与假设（执行前）
day_M2_skill800已完整800it，无数值异常；原3seed评测rough7/48、boxes0/48，已确定未过原M2门，其余评测继续完成。小DR还不足以获得动作配合。
用户问是否不会抬脚，已有48箱体轨迹显示：目标已有明显尝试，腿跟踪误差约.06–.25rad，实际相对机身收腿通常2–3cm，离地并世界上升2cm的代理样本<1%。单腿固定机身动作网格收腿估计前6.6/后5.8cm，不能证明动态不可达。
本次M1 best的thigh std约.10–.14，乘.25rad scale后只有.025–.036rad未滤波随机幅度；5Hz滤波进一步压小。假设：继承平地低噪声后缺乏发现卸载/移重心/抬轮时序的探索。均值已接近动作边界是反证之一，故不能宣称已证明探索不足；这是一次信息性单变量诊断。

## 唯一变量与回退
按D9回本次M1 best（SHA6b9961686806089193e81f194173210bfa46bd881076d971172f39068bc2958b），M2几何/skill DR/原cmd±.5/±.15/±.6、seed601、2048env、网络/奖励/原PPO参数和optimizer继承均不变。
只把初始12个腿Gaussian std_param设.5（合同D3初始std值）；4轮std保持checkpoint值，actor均值网络/critic/optimizer状态不改。std之后仍由原native PPO学习，不加std floor或新loss。不改变动作物理scale/软限位/滤波/7.56上限。
安装版Gaussian已核为std_type=scalar，16维独立参数。入口在learn前保存std重置前后实际值，验证轮通道逐值不变。

## 有界run与原门
day_M2_legstd400：400it@2048，seed601，--dr-profile skill --leg-init-std .5，从本次M1 best起；新目录，不覆盖800run。
这是本次R-002新预算失败后的唯一≤400it诊断，按AGENTS4.2执行，不再请求例行确认。原800方案已按原样完整跑完，本诊断不会混作其结果。
只对最终model399做一次同一正式评测：原3seed×5地形×16episode，原80%/速度/饱和/卡滞/flat保留门完全不变。评测使用确定性均值动作，不能靠增加随机性“碰巧过门”。PASS直接M3；FAIL不再追加本轮PPO参数试跑，形成下一步方案与证据。
数值异常/资源门仍立即停该run诊断；2h无有效进展交棒。无需重复M0、ABI smoke或旧课程回归。


### R-002 / DEV-014 收工 · 2026-12-12T10:53:21.247549+08:00
800+400均完成且无数值异常；最终粗糙47/48无物理失败，但cap4.96s且箱体0/up0/down13/48，M2 FAIL。脚离地代理FL约2.75%、RR0，未形成可靠越障；非动态不可达证明。用户要求交DSH，本棒不再启训练。详细文件HANDOFF-TO-DSH-20261212.md。
