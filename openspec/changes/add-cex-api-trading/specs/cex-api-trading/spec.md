## ADDED Requirements

### Requirement: 交易模型真实交易配置
系统 SHALL在现有交易模型创建流程中支持真实交易所API配置。

#### Scenario: 真实交易模型创建
- **WHEN** 用户在添加模型界面选择真实交易模式
- **AND** 选择交易所类型（币安、欧易等）
- **AND** 输入交易所API密钥和Secret
- **THEN** 系统 SHALL验证API密钥有效性
- **AND** 创建支持真实交易的模型
- **AND** 保存交易所配置信息

#### Scenario: 模拟和真实交易模式切换
- **WHEN** 用户查看模型列表
- **THEN** 系统 SHALL显示每个模型的交易模式（模拟/真实）
- **AND** 区分显示模拟交易和真实交易的历史记录
- **AND** 保持两种模式的独立运行

### Requirement: 真实交易执行引擎
系统 SHALL扩展现有TradingEngine支持真实交易所API交易。

#### Scenario: AI决策真实交易执行
- **WHEN** AI系统产生交易决策且模型为真实交易模式
- **THEN** 系统 SHALL调用交易所API执行真实交易
- **AND** 获取交易所订单ID和执行结果
- **AND** 记录真实交易到exchange_trades表
- **AND** 更新本地账户状态

#### Scenario: 模拟交易兼容性保持
- **WHEN** AI系统产生交易决策且模型为模拟交易模式
- **THEN** 系统 SHALL继续使用现有模拟交易逻辑
- **AND** 保持现有数据库结构不变
- **AND** 确保现有功能完全兼容

### Requirement: 交易所API集成
系统 SHALL集成主流交易所API支持真实交易操作。

#### Scenario: 币安API交易调用
- **WHEN** 系统需要执行币安真实交易
- **THEN** 系统 SHALL使用币安现货交易API
- **AND** 处理买入和卖出订单
- **AND** 获取交易执行状态和结果

#### Scenario: API连接状态监控
- **WHEN** 系统运行时
- **THEN** 系统 SHALL定期测试交易所API连接
- **AND** 监控API调用成功率
- **AND** 在连接失败时记录错误日志

### Requirement: 真实账户信息同步
系统 SHALL同步真实交易所账户信息到本地数据库。

#### Scenario: 账户余额同步
- **WHEN** 真实交易模型运行时
- **THEN** 系统 SHALL查询交易所账户余额
- **AND** 同步本地数据库余额信息
- **AND** 计算真实收益统计

#### Scenario: 交易历史同步
- **WHEN** 真实交易执行完成后
- **THEN** 系统 SHALL获取交易所交易历史
- **AND** 同步到本地exchange_trades表
- **AND** 关联AI决策记录

### Requirement: 真实交易风险控制
系统 SHALL为真实交易提供额外的安全控制机制。

#### Scenario: 交易限额验证
- **WHEN** AI决策执行真实交易前
- **THEN** 系统 SHALL检查预设交易限额
- **AND** 验证账户余额是否充足
- **AND** 在超出限额时阻止交易执行

#### Scenario: API密钥安全管理
- **WHEN** 存储交易所API密钥
- **THEN** 系统 SHALL使用加密方式存储敏感信息
- **AND** 限制API密钥的访问权限
- **AND** 提供密钥更新和删除功能

### Requirement: 真实交易监控和展示
系统 SHALL在现有界面中展示真实交易相关信息。

#### Scenario: 真实交易状态显示
- **WHEN** 用户查看真实交易模型
- **THEN** 系统 SHALL显示交易所连接状态
- **AND** 展示真实账户余额信息
- **AND** 区分显示真实交易记录

#### Scenario: 交易异常处理
- **WHEN** 真实交易执行失败
- **THEN** 系统 SHALL记录详细错误信息
- **AND** 提供交易失败重试机制
- **AND** 在界面中显示异常状态