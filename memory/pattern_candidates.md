# Pattern Candidates

这里存放“从具体改稿反馈中抽象出的候选模式”。

只有当你明确确认后，这些模式才会进入 `memory/reusable_patterns.yaml`。

## 状态说明

- `approved`：已确认并入正式池
- `rejected`：已否决或判定重复，不入正式池
- `proposed`：继续观察，暂不转正

## 当前记录


### 2026-04-02 12:55 | rejected
- source: 用户对第一版成稿的反馈
- pattern_name: 现实入口先成立
- applies_to: 克系短篇, 调查型怪谈
- generalized_rule: 开头先把职业、机构与现实事务写实，再慢慢放出异常
- keep: 真实职业逻辑, 慢渗透
- avoid: 先有恐怖布景, 后补现实逻辑
- reason: 与正式池中的“现实先于恐怖”重复，保留正式项即可
- user_confirmation: rejected


### 2026-04-02 13:03 | approved
- source: 用户对《第七码头门诊记录》的反馈
- pattern_name: 身份信息后置揭示
- applies_to: 克系短篇, 第一人称叙事, 调查型怪谈
- generalized_rule: 人物身份不要开头自我介绍，而要在处理事务、对话和环境互动里逐步露出。
- keep: 职业细节, 现实质感, 信息递进
- avoid: 我叫某某, 我是某某, 履历式起手
- reason: 用户明确要求身份在故事推进过程中自然透露
- user_confirmation: approved


### 2026-04-02 13:03 | approved
- source: 用户对《第七码头门诊记录》的反馈
- pattern_name: 异常机制与台词一致
- applies_to: 克系短篇, 制度型恐怖, 怪异渗透故事
- generalized_rule: 人物台词、旁白和世界机制必须统一到同一条异常逻辑上，不能一处写带回去、一处写改造替换。
- keep: 同化, 改造, 替换, 机制一致性
- avoid: 台词比机制更玄, 设定前后自相矛盾
- reason: 用户指出台词和情节机制发生了错位
- user_confirmation: approved


### 2026-04-02 13:10 | approved
- source: 用户对《第七码头门诊记录》的第二轮反馈
- pattern_name: 结尾机制必须前置铺垫
- applies_to: 克系短篇, 反转结尾, 第一人称怪谈
- generalized_rule: 若结尾要揭示主角已受影响，前文必须先出现同类征象，例如失忆、代行行为、字迹异常、事后不记得自己做过什么。
- keep: 机制递进, 前后照应, 征象前置
- avoid: 最后突然翻牌, 前文毫无同类案例
- reason: 用户要求医生结尾被改造的结果必须由前文病例和征象串起来
- user_confirmation: approved


### 2026-04-02 14:20 | approved
- source: 用户对《第七码头的回声》的反馈
- pattern_name: 第一人称伏笔先轻后明
- applies_to: 第一人称怪谈, 克系短篇, 反转结尾
- generalized_rule: 若主角本人也会受异常影响，前期只能出现可被忽略或合理化的小失误、小异样，不能过早把异常痕迹写得太明。
- keep: 迟钝感, 合理化, 轻微失误, 后期回看成立
- avoid: 开篇不久就让主角明确察觉自己被影响, 伏笔过重
- reason: 用户明确要求第一视角下早期症状应是不在意或没放在心上的
- user_confirmation: approved


### 2026-04-02 14:20 | approved
- source: 用户对《第七码头的回声》的反馈
- pattern_name: 标题必须匹配叙述形式
- applies_to: 短篇小说, 伪档案体, 第一人称叙事
- generalized_rule: 标题若宣称是记录、报告、证词、案卷等形式，正文就要真正采用相应文体；若正文是常规叙事，就改标题，不制造形式误导。
- keep: 标题与文体一致, 阅读预期稳定
- avoid: 门诊记录式标题配常规叙事正文, 形式承诺落空
- reason: 用户指出标题与正文体裁不一致会削弱文本说服力
- user_confirmation: approved


### 2026-04-02 14:20 | approved
- source: 用户对《第七码头的回声》的反馈
- pattern_name: 异常蔓延必须交代传播路径
- applies_to: 克系短篇, 渗透型怪谈, 制度型恐怖
- generalized_rule: 若异常会从首批接触者扩散到城市其他人，必须明确它通过什么中介蔓延，例如同住环境、公共设施、广播线路、通风井、积水或重复接触行为。
- keep: 传播中介, 因果链, 现实渠道
- avoid: 只写蔓延结果, 不交代为什么会蔓延
- reason: 用户明确指出故事中的蔓延缺乏解释
- user_confirmation: approved


### 2026-04-02 14:20 | approved
- source: 用户对《第七码头的回声》的反馈
- pattern_name: 群体症状也要保留个体因果
- applies_to: 医疗叙事, 群像怪谈, 克系短篇
- generalized_rule: 即使多个病例表现出同一类异常，每个典型病例的反应和台词也必须有其个人经历支撑，不能只为了传达设定而说话。
- keep: 个体处境, 情感前因, 台词动机
- avoid: 病例台词只服务世界观说明, 与人物经历脱节
- reason: 用户指出水手那句台词与其具体遭遇对不上
- user_confirmation: approved


### 2026-04-02 14:40 | approved
- source: 用户对《第七码头的回声》的新一轮反馈
- pattern_name: 开头只呈现疑点不提前定性
- applies_to: 第一人称悬疑, 克系短篇, 调查型怪谈
- generalized_rule: 开头可以归拢异常现象，但主角不应过早说破这些现象的本质，只能意识到它们有关联或值得单独记录。
- keep: 病历归拢, 疑点成立, 认知未完成
- avoid: 开头直接总结真相, 主角先于剧情得出本质判断
- reason: 用户要求主角在事件推进中逐渐了解真相，而不是开头就下结论
- user_confirmation: approved


### 2026-04-02 14:40 | approved
- source: 用户对《第七码头的回声》的新一轮反馈
- pattern_name: 真相揭露只给半步解释
- applies_to: 克系短篇, 真相揭露段, 对话揭示
- generalized_rule: 真相阶段不要把机制一次性讲完，只给关键碎片、暗示性对话和可验证征象，让读者自己把因果链补齐。
- keep: 留白, 暗示, 对话中的缺口, 读者参与推理
- avoid: 说明书式揭秘, 一段话交代全部设定和机制
- reason: 用户明确要求真相揭露阶段不要把故事全说透
- user_confirmation: approved


### 2026-04-02 14:40 | approved
- source: 用户对《第七码头的回声》的新一轮反馈
- pattern_name: 收束句不要再加解释性尾饰
- applies_to: 短篇结尾, 反转收束, 怪谈余味
- generalized_rule: 结尾若已经有强信息点，就不要再补一个解释意味较重的小细节去强调它，让最后一句停在最核心的异样上。
- keep: 干脆停笔, 余味, 信息集中
- avoid: 结尾再补多余注脚, 用小细节重复强调已经成立的惊悚点
- reason: 用户指出结尾“句号”细节显得多余
- user_confirmation: approved


### 2026-04-02 14:58 | approved
- source: 用户对《第七码头的回声》的流程反馈
- pattern_name: 主角与异常接触要保持证据不足
- applies_to: 克系短篇, 调查型怪谈, 外海异象段
- generalized_rule: 主角探查异常源头时，优先只接触到仪器异常、气味、水痕、磨痕、浪纹和一闪而过的疑似轮廓，不要安排稳定、清晰、可确认的正面目击。
- keep: 似有似无, 痕迹先行, 主角也不确定, 读者自行判断
- avoid: 主角与神秘生物直接照面, 近距离完整外貌展示
- reason: 用户明确要求主角与异常存在的接触应保持不确定性
- user_confirmation: approved


### 2026-04-02 14:58 | proposed
- source: 用户对《第七码头的回声》的流程反馈
- pattern_name: 合作关系只露利益链
- applies_to: 克系短篇, 知情人对话, 真相揭露段
- generalized_rule: 知情人对话阶段应优先揭露“双方已在合作”以及合作带来的利益与代价，而不是把传播机制、改造方式和全套设定一次说完。
- keep: 利益交换, 默认态度, 暗示合作, 留白机制
- avoid: 知情人像说明书一样解释世界观, 一段话把谜底讲透
- reason: 适用于知情人对话型故事，但目前仍需更多样本验证是否值得全局转正
- user_confirmation: pending
