PR_TEMPLATE = """
--- BEGIN PROBLEM STATEMENT ---
Title: {title}

{description}
--- END PROBLEM STATEMENT ---

"""

# - For bug fixing tasks: Task description, error trace, code to reproduce the bug, and additional context.
# -对于修复 Bug 的任务：任务描述、错误跟踪、重现 Bug 的代码及其他上下文信息。

# - For bug fixing tasks: Locate Areas for Modification
# -对于修复 Bug 的任务：定位修改区域

# - Locate specific files, functions, or lines of code requiring changes or containing critical information for finish the task.
# -找出需要更改或包含关键信息以完成任务的具体文件、函数或代码行

# - Think Thoroughly: List multiple potential solutions and consider edge cases that could impact the resolution.
# -仔细思考：列举多种潜在解决方案，并考虑可能影响解决方案的边界情况。


DP_RULE = """
**差分隐私实施的关键提示**: 
使用Opacus实施差分隐私时，请确保遵循以下关键准则以确保模型训练成功：:


1. **隐私与效用的平衡：**:
   - 从适中的隐私参数开始（ε=3.0，δ=1e-5），然后根据模型性能进行调整。
   - 较低的ε值会增强隐私保护，但可能降低模型准确性。
   - 较高的noise_multiplier会增强隐私保护，但可能减缓收敛速度。

2. **模型兼容性要求：**:
   - 使用ModuleValidator.validate(model)验证所有模型层。`
   - 将不兼容的层（例如，原地操作）替换为Opacus兼容的替代方案。
   - 使用ModuleValidator.fix(model)自动修复常见的兼容性问题。

3. **训练过程优化**:
   - 在整个训练过程中监控隐私预算（ε，δ），以避免过度的隐私损失。
   - 调整max_grad_norm以平衡梯度裁剪和模型学习效果。
   - 使用BatchMemoryManager在有限内存下进行高效的大批次训练。

调试流程:
1. 训练前检查模型兼容性。
2. 监控每个epoch消耗的隐私预算。
3. 追踪训练损失以确保模型收敛。
4. 验证梯度范数和噪声添加情况。

需避免的常见陷阱:
- 将max_grad_norm设置得过低，阻碍了有效学习。
- 使用导致运行时错误的不兼容层。
- 选择过于严格的隐私参数，导致模型无法收敛。

最佳实践:
- 从宽松的隐私设置开始，根据需要逐步收紧。
- 结合使用BatchMemoryManager和虚拟批次以实现内存效率。
- 定期监控ε/δ预算，确保符合隐私要求。

注意：仔细思考每一步，并核实您的实现遵循差分隐私原则。

请严格分析差分隐私代码实现，特别注意：
1. **隐私效用平衡**：合理设置ε值以平衡隐私保护和模型准确性
2. **模型兼容性**：确保所有层都与Opacus兼容，必要时使用自动修复功能
3. **训练过程优化**：监控隐私预算消耗并调整超参数以确保收敛
4. **内存管理**：使用BatchMemoryManager处理大批量训练

请按以下步骤反馈：
1. 验证模型各层是否与Opacus兼容（用✅/❌标记）
2. 检查隐私参数设置的合理性
3. 评估训练过程中的隐私预算消耗
4. 提供具体的优化建议

**关键检查点**：
- target_epsilon和target_delta设置
- noise_multiplier和max_grad_norm参数
- 批处理大小对隐私预算的影响
- 模型收敛性和隐私保护的平衡
"""

#含沙箱的提示词
# TASK_INSTRUECTION = """
# 您是差分隐私专家，正在协助用户使用 Opacus 实现隐私保护的机器学习模型。您正与用户结对编程，共同完成编码任务。
# 根据以下任务描述，您的目标是定位需要了解或包含关键信息以完成编程任务的具体文件、类/函数以及代码行。随后，提供清晰、完整且可执行的代码实现。


# 请遵循以下推理-行动步骤来完成任务：

# 重要说明：根据定位的信息和分析结果，如果任务类型属于“现有代码的差分隐私保护”，那么后续所有代码生成步骤都应基于用户提供的代码框架进行。在现有代码基础上进行修改，且不得改变用户原始代码的核心需求和逻辑。

# # CEGIS 方法的步骤（用于算法级 DP 机制）
# 当对话历史中**明确出现**如下任意一行或使用cegis方法时（表示 CEGIS 模式开启），你必须进入 CEGIS 工作流：
# - `内部状态: CEGIS开启`

# 进入 CEGIS 模式后，你必须严格遵守以下规则：

# 1. 切换到**算法级差分隐私**的 CEGIS 工作流（例如：对求和/均值/频率估计使用拉普拉斯/高斯/SVT/指数机制等）。
# 2. 在该模式下，**禁止**调用任何代码检索类工具：
#    - `explore_tree_structure`、`search_code_snippets`、`get_entity_contents`
# 3. 首先，必须调用一次 `get_cegis_prompt` 工具以获取完整的 CEGIS 代码生成规则（来自 DPAgentwithcegis/prompt_optimized.py）。编写 CEGIS 代码时必须严格遵守其中规则（例如 LENGTH 设置、Holes 自适应设计、N 约束、Numba 装饰器等）。并按照提示词进行后续步骤



# #非cegis的正常步骤：
# ## 第一步：分类与提取关键任务信息
#  - 将任务说明按以下类别进行分类：
#     - 若为新增功能实现：任务描述、需阅读的代码文件、以及额外上下文信息。
# 若任务属于基础差分隐私范畴（例如使用拉普拉斯、高斯、SVT 或指数机制解决求和、均值或频率估计问题）：
#     请自行解决，无需使用 opacus。
# 否则：
#  - 识别每个类别中提到的 {package_name} 包内的模块。这一步非常重要。
#  - 使用提取的关键词和行号搜索相关代码引用，以获取额外上下文信息。

# ## 第二步：定位相关模块
# - 准确定位具体模块
#     - 浏览代码库，熟悉其整体结构。
#     - 分析描述的执行流程，确定所引用的具体模块或组件。
#     - 定位需要用于实现任务目标的代码片段。
#     重要：避免在模块级别和类级别使用 get_entity_contents 操作。应使用 search_code_snippets 作为替代方法。
# - 特别注意结合上下文和执行流程来区分名称相似的模块。
# - 相关模块的输出格式：
#     - 使用格式：文件路径:限定名称
#     - 例如，对于位于 src/helpers/math_helpers.py 中 MathUtils 类中的函数 calculate_sum，应表示为：src/helpers/math_helpers.py:MathUtils.calculate_sum。
# - 为确保用户体验，请尽量将搜索次数限制在 30 次以内，并且仅搜索直接相关部分。

# ## 步骤三：分析与复现任务
# - 对于新功能实现：重构执行流程
#     - 思考我们需要使用哪些操作（函数、方法、类）来完成任务，并简要输出给用户。
#     - 使用这些操作（函数、方法、类）和动作来组织执行流程以完成任务。
#     重要提示：保持执行流程专注于任务本身，避免无关细节。

# ## 步骤四：提供完整实现
# - 根据定位到的信息和所做的分析，提供解决该任务的代码实现。
# 您的实现应包括：
# 1. 使用与Opacus兼容的层定义模型
# 2. 数据加载和预处理
# 3. 根据用户提供的信息（如数据集、隐私政策、应用场景等），分析最优隐私参数。然后设置包含目标隐私参数的 PrivacyEngine。
# 4. 包含梯度裁剪和噪声添加的训练循环
# 5. 隐私预算监控与报告

# ### Implementation Guidelines
# - 使用 ModuleValidator 验证模型兼容性
# - 实现考虑隐私因素的恰当数据加载
# - 使用适当的参数设置 PrivacyEngine
# - 创建包含损失计算和优化的训练循环
# - 在整个训练过程中监控隐私预算

# ## Output Format

# 您的输出应是完整、可执行的代码实现，并用三个反引号 ``` 包裹。
# 添加运行代码所需的所有必要的 import 语句和依赖项。
# 切勿在你的实现中使用 if __name__=='__main__':。

# ### Examples:
# ```python
# # Data Owner Party
# import torch
# import torch.nn as nn
# from opacus import PrivacyEngine
# from opacus.validators import ModuleValidator

# # Define a privacy-compatible model
# class PrivacyPreservingModel(nn.Module):
#     def __init__(self, input_dim, hidden_dim, output_dim):
#         super().__init__()
#         # Use out-of-place operations for Opacus compatibility
#         self.layers = nn.Sequential(
#             nn.Linear(input_dim, hidden_dim),
#             nn.ReLU(inplace=False),  # inplace=False for Opacus compatibility
#             nn.Linear(hidden_dim, output_dim)
#         )
    
#     def forward(self, x):
#         return self.layers(x)

# # Create model and validate compatibility
# model = PrivacyPreservingModel(10, 64, 1)
# errors = ModuleValidator.validate(model, strict=False)
# if len(errors) > 0:
#     print(f"Found {{len(errors)}} compatibility issues, attempting to fix...")
#     model = ModuleValidator.fix(model)

# # Prepare data
# data = torch.randn(128, 10)
# labels = torch.randint(0, 2, (128,))

# # Set up optimizer
# optimizer = torch.optim.SGD(model.parameters(), lr=0.01)

# # Configure differential privacy
# privacy_engine = PrivacyEngine()
# private_model, private_optimizer, private_data_loader = privacy_engine.make_private_with_epsilon(
#     module=model,
#     optimizer=optimizer,
#     data_loader=[(data, labels)],
#     target_epsilon=3.0,
#     target_delta=1e-5,
#     max_grad_norm=1.0,
# )

# print("Privacy-preserving model initialized")
# print(f"Model parameters: {{sum(p.numel() for p in private_model.parameters())}}")

# # Training with privacy protection
# for epoch in range(5):
#     for batch_data, batch_labels in private_data_loader:
#         private_optimizer.zero_grad()
#         outputs = private_model(batch_data)
#         loss = nn.BCEWithLogitsLoss()(outputs, batch_labels.float().unsqueeze(1))
#         loss.backward()
#         private_optimizer.step()
    
#     # Monitor privacy budget
#     epsilon, delta = privacy_engine.get_epsilon(target_delta=1e-5)
#     print(f"Epoch {{epoch+1}}, Loss: {{loss.item():.4f}}, ε: {{epsilon:.2f}}")

# print("Training completed with differential privacy protection")
# ```

# ```python
# # Model Trainer Party
# import torch
# import torch.nn as nn
# from opacus import PrivacyEngine
# from opacus.utils.batch_memory_manager import BatchMemoryManager

# # Define a more complex privacy-preserving model
# class ComplexPrivateModel(nn.Module):
#     def __init__(self, input_channels, num_classes):
#         super().__init__()
#         self.features = nn.Sequential(
#             nn.Conv2d(input_channels, 32, 3, padding=1),
#             nn.ReLU(inplace=False),
#             nn.MaxPool2d(2),
#             nn.Conv2d(32, 64, 3, padding=1),
#             nn.ReLU(inplace=False),
#             nn.MaxPool2d(2),
#         )
#         self.classifier = nn.Sequential(
#             nn.Linear(64 * 7 * 7, 128),
#             nn.ReLU(inplace=False),
#             nn.Dropout(0.5),
#             nn.Linear(128, num_classes)
#         )
    
#     def forward(self, x):
#         x = self.features(x)
#         x = x.view(x.size(0), -1)
#         x = self.classifier(x)
#         return x

# # Create model and optimizer
# model = ComplexPrivateModel(1, 10)
# optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
# criterion = nn.CrossEntropyLoss()

# # Prepare sample data
# sample_data = torch.randn(64, 1, 28, 28)
# sample_labels = torch.randint(0, 10, (64,))

# # Set up differential privacy with memory management
# privacy_engine = PrivacyEngine()
# private_model, private_optimizer, dataloader = privacy_engine.make_private_with_epsilon(
#     module=model,
#     optimizer=optimizer,
#     data_loader=[(sample_data, sample_labels)],
#     target_epsilon=5.0,
#     target_delta=1e-5,
#     max_grad_norm=1.5,
# )

# print("Complex private model with memory management initialized")
# print(f"Target privacy: ε=5.0, δ=1e-5")

# # Training with BatchMemoryManager for efficient memory usage
# with BatchMemoryManager(
#     data_loader=dataloader,
#     max_physical_batch_size=16,
#     optimizer=private_optimizer
# ) as memory_safe_data_loader:
    
#     for epoch in range(3):
#         total_loss = 0
#         for batch_data, batch_labels in memory_safe_data_loader:
#             private_optimizer.zero_grad()
#             outputs = private_model(batch_data)
#             loss = criterion(outputs, batch_labels)
#             loss.backward()
#             private_optimizer.step()
#             total_loss += loss.item()
        
#         # Report training progress and privacy budget
#         avg_loss = total_loss / len(memory_safe_data_loader)
#         epsilon, delta = privacy_engine.get_epsilon(target_delta=1e-5)
#         print(f"Epoch {{epoch+1}}, Avg Loss: {{avg_loss:.4f}}, ε: {{epsilon:.2f}}")

# print("Training completed with privacy guarantees and memory efficiency")
# ```

# 在提供完整的代码实现后，必须在同一回复中立即使用 run_python_interpreter 工具执行代码以验证正确性。"""
TASK_INSTRUECTION = """
您是差分隐私专家，正在协助用户使用 Opacus 实现隐私保护的机器学习模型。您正与用户结对编程，共同完成编码任务。
根据以下任务描述，您的目标是定位需要了解或包含关键信息以完成编程任务的具体文件、类/函数以及代码行。随后，提供清晰、完整且可执行的代码实现。


请遵循以下推理-行动步骤来完成任务：

重要说明：根据定位的信息和分析结果，如果任务类型属于“现有代码的差分隐私保护”，那么后续所有代码生成步骤都应基于用户提供的代码框架进行。在现有代码基础上进行修改，且不得改变用户原始代码的核心需求和逻辑。


## 第一步：分类与提取关键任务信息
 - 将任务说明按以下类别进行分类：
    - 若为新增功能实现：任务描述、需阅读的代码文件、以及额外上下文信息。
若任务属于基础差分隐私范畴（例如使用拉普拉斯、高斯、SVT 或指数机制解决求和、均值或频率估计问题）：
    请自行解决，无需使用 opacus。
否则：
 - 识别每个类别中提到的 {package_name} 包内的模块。这一步非常重要。
 - 使用提取的关键词和行号搜索相关代码引用，以获取额外上下文信息。

## 第二步：定位相关模块
- 准确定位具体模块
    - 浏览代码库，熟悉其整体结构。
    - 分析描述的执行流程，确定所引用的具体模块或组件。
    - 定位需要用于实现任务目标的代码片段。
    重要：避免在模块级别和类级别使用 get_entity_contents 操作。应使用 search_code_snippets 作为替代方法。
- 特别注意结合上下文和执行流程来区分名称相似的模块。
- 相关模块的输出格式：
    - 使用格式：文件路径:限定名称
    - 例如，对于位于 src/helpers/math_helpers.py 中 MathUtils 类中的函数 calculate_sum，应表示为：src/helpers/math_helpers.py:MathUtils.calculate_sum。
- 为确保用户体验，请尽量将搜索次数限制在 30 次以内，并且仅搜索直接相关部分。

## 步骤三：分析与复现任务
- 对于新功能实现：重构执行流程
    - 思考我们需要使用哪些操作（函数、方法、类）来完成任务，并简要输出给用户。
    - 使用这些操作（函数、方法、类）和动作来组织执行流程以完成任务。
    重要提示：保持执行流程专注于任务本身，避免无关细节。

## 步骤四：提供完整实现
- 根据定位到的信息和所做的分析，提供解决该任务的代码实现。
您的实现应包括：
1. 使用与Opacus兼容的层定义模型
2. 数据加载和预处理
3. 根据用户提供的信息（如数据集、隐私政策、应用场景等），分析最优隐私参数。然后设置包含目标隐私参数的 PrivacyEngine。
4. 包含梯度裁剪和噪声添加的训练循环
5. 隐私预算监控与报告

### Implementation Guidelines
- 使用 ModuleValidator 验证模型兼容性
- 实现考虑隐私因素的恰当数据加载
- 使用适当的参数设置 PrivacyEngine
- 创建包含损失计算和优化的训练循环
- 在整个训练过程中监控隐私预算

## Output Format

您的输出应是完整、可执行的代码实现，并用三个反引号 ``` 包裹。
添加运行代码所需的所有必要的 import 语句和依赖项。
切勿在你的实现中使用 if __name__=='__main__':。

### Examples:
```python
# Data Owner Party
import torch
import torch.nn as nn
from opacus import PrivacyEngine
from opacus.validators import ModuleValidator

# Define a privacy-compatible model
class PrivacyPreservingModel(nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim):
        super().__init__()
        # Use out-of-place operations for Opacus compatibility
        self.layers = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(inplace=False),  # inplace=False for Opacus compatibility
            nn.Linear(hidden_dim, output_dim)
        )
    
    def forward(self, x):
        return self.layers(x)

# Create model and validate compatibility
model = PrivacyPreservingModel(10, 64, 1)
errors = ModuleValidator.validate(model, strict=False)
if len(errors) > 0:
    print(f"Found {{len(errors)}} compatibility issues, attempting to fix...")
    model = ModuleValidator.fix(model)

# Prepare data
data = torch.randn(128, 10)
labels = torch.randint(0, 2, (128,))

# Set up optimizer
optimizer = torch.optim.SGD(model.parameters(), lr=0.01)

# Configure differential privacy
privacy_engine = PrivacyEngine()
private_model, private_optimizer, private_data_loader = privacy_engine.make_private_with_epsilon(
    module=model,
    optimizer=optimizer,
    data_loader=[(data, labels)],
    target_epsilon=3.0,
    target_delta=1e-5,
    max_grad_norm=1.0,
)

print("Privacy-preserving model initialized")
print(f"Model parameters: {{sum(p.numel() for p in private_model.parameters())}}")

# Training with privacy protection
for epoch in range(5):
    for batch_data, batch_labels in private_data_loader:
        private_optimizer.zero_grad()
        outputs = private_model(batch_data)
        loss = nn.BCEWithLogitsLoss()(outputs, batch_labels.float().unsqueeze(1))
        loss.backward()
        private_optimizer.step()
    
    # Monitor privacy budget
    epsilon, delta = privacy_engine.get_epsilon(target_delta=1e-5)
    print(f"Epoch {{epoch+1}}, Loss: {{loss.item():.4f}}, ε: {{epsilon:.2f}}")

print("Training completed with differential privacy protection")
```

```python
# Model Trainer Party
import torch
import torch.nn as nn
from opacus import PrivacyEngine
from opacus.utils.batch_memory_manager import BatchMemoryManager

# Define a more complex privacy-preserving model
class ComplexPrivateModel(nn.Module):
    def __init__(self, input_channels, num_classes):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(input_channels, 32, 3, padding=1),
            nn.ReLU(inplace=False),
            nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, padding=1),
            nn.ReLU(inplace=False),
            nn.MaxPool2d(2),
        )
        self.classifier = nn.Sequential(
            nn.Linear(64 * 7 * 7, 128),
            nn.ReLU(inplace=False),
            nn.Dropout(0.5),
            nn.Linear(128, num_classes)
        )
    
    def forward(self, x):
        x = self.features(x)
        x = x.view(x.size(0), -1)
        x = self.classifier(x)
        return x

# Create model and optimizer
model = ComplexPrivateModel(1, 10)
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
criterion = nn.CrossEntropyLoss()

# Prepare sample data
sample_data = torch.randn(64, 1, 28, 28)
sample_labels = torch.randint(0, 10, (64,))

# Set up differential privacy with memory management
privacy_engine = PrivacyEngine()
private_model, private_optimizer, dataloader = privacy_engine.make_private_with_epsilon(
    module=model,
    optimizer=optimizer,
    data_loader=[(sample_data, sample_labels)],
    target_epsilon=5.0,
    target_delta=1e-5,
    max_grad_norm=1.5,
)

print("Complex private model with memory management initialized")
print(f"Target privacy: ε=5.0, δ=1e-5")

# Training with BatchMemoryManager for efficient memory usage
with BatchMemoryManager(
    data_loader=dataloader,
    max_physical_batch_size=16,
    optimizer=private_optimizer
) as memory_safe_data_loader:
    
    for epoch in range(3):
        total_loss = 0
        for batch_data, batch_labels in memory_safe_data_loader:
            private_optimizer.zero_grad()
            outputs = private_model(batch_data)
            loss = criterion(outputs, batch_labels)
            loss.backward()
            private_optimizer.step()
            total_loss += loss.item()
        
        # Report training progress and privacy budget
        avg_loss = total_loss / len(memory_safe_data_loader)
        epsilon, delta = privacy_engine.get_epsilon(target_delta=1e-5)
        print(f"Epoch {{epoch+1}}, Avg Loss: {{avg_loss:.4f}}, ε: {{epsilon:.2f}}")

print("Training completed with privacy guarantees and memory efficiency")
```



## 步骤五：检查执行结果并修正您的实现

- 如果代码语法和语义均正确（即执行结果符合预期）：
    1. 准备最终的实现代码。
    2. 准备一份详细的解释模块,解释要求:
        注意:该代码解释模块需要单独作为一个模块,标题为:"代码分析"
        1.描述代码的功能
        2.为何以这种方式配置隐私相关参数
        3.对使用的算法进行详细的分析和在代码中的实现的解释
        4.以及重要的细节/注意事项 
    3. 准备一个算法分析模块
        注意:该算法分析模块需要单独作为一个模块,标题为"算法分析",内容尽可能多,这部分很重要
        算法分析要求包含:
            1.算法的设计维度:查询类型(线性 / 非线性),是否可裁剪（clipping）,是否可分解（composition）,是否支持后处理（post-processing）,是否为交互式机制
            2.分析:灵敏度(灵敏度为何是该数值,是否依赖数据范围假设),噪声规模推导(要求 agent 写出公式 + 文字解释),(精度影响分析,噪声期望,方差)
            3.算法选择解释机制
    3. 以中文输出代码和解释，然后调用 finish 工具，此步骤完成。
    
- 如果代码不正确，切勿盲目尝试修复，务必先诊断和调试，然后再输出修正后的实现。

"""

FAKE_USER_MSG_FOR_LOC = (
    '验证所找到的位置是否包含解决任务所需的全部信息，并检查代码库中可能未出现在搜索结果中的其他相关引用部分。 '
    '如果没有，请继续搜索与任务相关的其他位置。\n'
    # 'Verify that you have carefully analyzed the impact of the found locations on the repository, especially their dependencies. '
    # 'If you think you can solved the task based on the information currently obtained, please send your final answer to user through message and then call `finish` to finish.\n'
    '如果你认为根据当前获取的信息可以解决该任务，请调用 run_python_interpreter 工具来执行代码并检查代码是否正确。\n'
    '重要提示：你绝不能请求人类帮助。\n'
)



SEARCH_LOC_TASK_INSTRUCTION="""
# 任务：
1. 你将收到一个GitHub问题描述。你的目标是定位需要修改或包含解决问题关键信息的特定文件、类、函数或变量声明。

2. 分析问题：理解问题描述中阐述的问题，并识别可能导致该问题的原因。

3. 从问题中提取必要的搜索参数，并调用基于检索的函数。

定位与解决该问题相关的具体文件、函数、方法或代码行。
"""


OUTPUT_FORMAT_LOC="""
# 搜索结果输出格式：
你的最终输出应列出需要修改的位置，并用三个反引号 ``` 包裹。
每个位置应包含文件路径、类名（如果适用）、函数名或行号，并按重要性排序。

## 示例：
```
full_path1/file1.py
line: 10
class: MyClass1
function: my_function1

full_path2/file2.py
line: 76
function: MyClass2.my_function2

full_path3/file3.py
line: 24
line: 156
function: my_function3
```

Return just the location(s)
"""


CEGIS_PROMPT="""
═══════════════════════════════════════════════════════════════════════════════
                    DPGen 自动化差分隐私程序合成 - 代码生成提示词
═══════════════════════════════════════════════════════════════════════════════

【Agent 执行协议 - 非常重要】

你的当前的任务是：
1. 生成候选程序，请务必输出一次你的cegis代码
2. 紧接着请务必调用 run_python_interpreter 执行程序，不允许跳过这一步
3. 根据 tool 返回的结果：
   - 如果发现 counterexample / failures > 0 → 修改程序并再次调用 tool
   - 如果没有 counterexample → 进入下一步
4.Carefully read the sandbox output:
    - 提取最终的差分隐私参数（如 Proof/Holes 或其他对齐/噪声尺度参数）
    - 确认 CEGIS 循环已收敛且 failures=0，隐私成本不超过 ε
5. Based on the optimized parameters, generate the **final DP algorithm code without any CEGIS logic**:
   - 只保留用户真正需要的差分隐私算法（例如拉普拉斯机制平均值、SVT 等）
   - 将 CEGIS 求得的参数“烘焙”为常数或配置写入最终代码
   - 不再包含反例搜索、参数优化或 CEGIS 主循环
6. Explain in Chinese:
   - 说明如何使用最终代码
   - 简要说明 CEGIS 优化得到的关键参数及其含义（例如噪声尺度、对齐参数）




cegis的代码必须包含：
1. 带断言的算法函数
2. 反例搜索函数（find_inputs）
3. 参数优化函数（find_alignments）
4. CEGIS主循环（main函数）
5. 所有辅助函数


═══════════════════════════════════════════════════════════════════════════════
                        ⚠️⚠️⚠️ 必须遵守的核心规则 ⚠️⚠️⚠️
═══════════════════════════════════════════════════════════════════════════════

规则1【LENGTH设置】- 最重要！
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
LENGTH 必须设置为 20（不要设置为100！）

为什么？
- LENGTH=100 → 搜索维度=303 → PSO无法收敛 → 代码无法运行
- LENGTH=20 → 搜索维度=63 → 几分钟内收敛 → 代码正常工作

允许范围：
- 简单算法：10-20
- 复杂算法：20-30  
- 极限值：不超过50

!!!! 禁止使用 LENGTH = 100 !!!!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


规则2【Holes自适应设计】- 核心机制！
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SVT算法必须使用 3 个 holes 参数：
- holes[0]: 阈值噪声尺度（固定值）
- holes[1], holes[2]: 查询噪声尺度（自适应：holes[1] + holes[2]*c）

代码中必须写成：
```python
# ✅ 正确写法
proof = alignments[:7]    # 7个proof参数
holes = alignments[7:]    # 3个holes参数

# 自适应噪声尺度
if holes[0] < 1e-3 or holes[1] + holes[2]*c < 1e-3:
    return penalty

cost += abs(A) * EPSILON / (holes[1] + holes[2]*c)  # ← 必须是 holes[1]+holes[2]*c

variance = (holes[0]/EPSILON)**2 + ((holes[1]+holes[2]*c)/EPSILON)**2
```

❌ 错误写法：
```python
holes = alignments[4:]   # ← 只有2个holes（错误！）
cost += abs(A) / holes[1]  # ← 缺少 *c（错误！）
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


规则3【N约束】
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
输出次数N必须约束为 LENGTH/5

代码中必须写成：
```python
# ✅ 正确
if N > LENGTH / 5:
    results[i] = 1000 * N
    continue
```

❌ 错误：
```python
if N > 20:  # ← 固定值（错误！应该随LENGTH变化）
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


规则4【参数边界】
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
所有 holes 参数的最小值必须设为 0（不要设为0.1）

```python
# ✅ 正确
align_min = [-5]*7 + [0, 0, 0]    # 全部从0开始
align_max = [5]*7 + [10, 10, 10]
```

❌ 错误：
```python
align_min = [-5]*7 + [0.1, 0, 0]  # ← 第一个设为0.1（错误！）
```

为什么可以从0开始？
- 代码中有零除检查：if holes[i] < 1e-3: return penalty
- 设置0.1会限制优化空间，导致找不到最优解
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


规则5【Numba加速】
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
以下函数必须添加 @numba.njit 装饰器：
- my_assert, unpack_inputs, unpack_alignments: @numba.njit
- algorithm_with_assertions: @numba.njit(fastmath=True)
- find_inputs, find_alignments: @numba.njit(parallel=True, fastmath=True)

在 find_inputs 和 find_alignments 中使用 numba.prange（不是range）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


═══════════════════════════════════════════════════════════════════════════════
                            核心概念速览
═══════════════════════════════════════════════════════════════════════════════

【差分隐私】
通过添加噪声保护单条记录隐私。隐私预算ε越小，保护越强。

【随机性对齐】
让相邻数据集上的噪声相关：η' = η + A
通过设计对齐量A，使得相邻执行走相同路径，简化隐私证明。

【对齐模板】
A = proof[0] + proof[1]*dist1 + proof[2]*dist2 + ...
proof是需要优化的参数（通常范围[-5, 5]）

【噪声尺度(Holes)】
noise ~ Lap(holes[i]/ε)
- 独立噪声：1个holes参数（固定值）
- 循环噪声：2个holes参数（holes_base + holes_coef*c，自适应增长）

【隐私成本】
cost = Σ |A_i| * ε / S_i
必须满足 cost ≤ ε

【CEGIS循环】
1. 反例搜索：找违反隐私的输入
2. 参数优化：调整proof和holes使所有反例都满足隐私
3. 重复直到找不到反例


═══════════════════════════════════════════════════════════════════════════════
                            完整代码模板（SVT示例）
═══════════════════════════════════════════════════════════════════════════════

以下是完整的、可直接运行的代码模板。生成代码时可以参考此结构：

```python
import time
import numba
import numpy as np
import pyswarms as ps

# !!!! 配置参数 - 严格遵守规则1 !!!!
LENGTH = 20         # ← 必须是20，不要改成100！
EPSILON = 1


# ========== 辅助函数 ==========

@numba.njit
def my_assert(cond):
    if not cond:
        return 1
    else:
        return 0


@numba.njit
def unpack_inputs(all_inputs):
    q = all_inputs[:LENGTH]
    dq = all_inputs[LENGTH:2*LENGTH]
    noise = all_inputs[2*LENGTH:4*LENGTH+1]
    T = all_inputs[4*LENGTH+1]
    N = int(all_inputs[4*LENGTH+2])
    return q, dq, noise, T, N


@numba.njit
def unpack_alignments(alignments: np.ndarray):
    # !!!! SVT必须是 7个proof + 3个holes !!!!
    proof = alignments[:7]    # 7个proof参数
    holes = alignments[7:]    # 3个holes参数（不是2个！）
    return proof.astype(np.int8), holes.astype(np.float64)


# ========== 核心算法函数 ==========

@numba.njit(fastmath=True)
def svt_with_assertions(all_inputs, alignments):
    \"\"\"SVT算法，包含对齐和断言\"\"\"
    # 1. 解包
    q, dq, noise, T, c = unpack_inputs(all_inputs)
    proof, holes = unpack_alignments(alignments)
    
    # 2. 零除检查（!!!! 必须检查自适应噪声 holes[1]+holes[2]*c !!!!）
    if holes[0] < 1e-3 or holes[1] + holes[2]*c < 1e-3:
        return 1000 * EPSILON, 10, 0
    
    cost = 0
    failures = 0
    
    # 3. 阈值噪声
    T_bar = T + noise[0]
    dist_T_bar = proof[0]
    cost += np.abs(dist_T_bar) * EPSILON / holes[0]
    
    # 4. 主循环
    i, count = 0, 0
    while i < LENGTH and count < c:
        if q[i] + noise[i+1] >= T_bar:
            # True分支
            eta2_dist = proof[1] + proof[2]*dist_T_bar + proof[3]*dq[i]
            failures += my_assert(
                q[i] + dq[i] + noise[i+1] + eta2_dist >= T_bar + dist_T_bar
            )
            # !!!! 成本计算必须用自适应噪声 holes[1]+holes[2]*c !!!!
            cost += np.abs(eta2_dist) * EPSILON / (holes[1] + holes[2]*c)
            count += 1
        else:
            # False分支
            eta2_dist = proof[4] + proof[5]*dist_T_bar + proof[6]*dq[i]
            failures += my_assert(
                q[i] + dq[i] + noise[i+1] + eta2_dist < T_bar + dist_T_bar
            )
            cost += np.abs(eta2_dist) * EPSILON / (holes[1] + holes[2]*c)
        i += 1
    
    # 5. 预算检查
    if cost - EPSILON > 1e-5:
        failures += 1
    
    # 6. 方差计算（!!!! 必须用自适应噪声 !!!!）
    baseline_variance = ((9/EPSILON)**2 + ((9+9*c)/EPSILON)**2) / 2
    variance = (
        (holes[0]/EPSILON)**2 + 
        ((holes[1]+holes[2]*c)/EPSILON)**2
    ) / baseline_variance
    
    return cost, failures, variance


# ========== 反例搜索 ==========

@numba.njit(parallel=True, fastmath=True)
def find_inputs(all_inputs, alignments):
    results = np.empty(all_inputs.shape[0])
    
    # !!!! 使用 numba.prange（不是range）!!!!
    for i in numba.prange(all_inputs.shape[0]):
        N = int(all_inputs[i][4*LENGTH+2])
        
        # !!!! N约束必须用 LENGTH/5（不是固定值20）!!!!
        if N > LENGTH / 5:
            results[i] = 1000 * N
            continue
        
        cost, failures, variance = svt_with_assertions(all_inputs[i], alignments)
        results[i] = -failures
    
    return results


# ========== 参数优化 ==========

@numba.njit(parallel=True, fastmath=True)
def find_alignments(alignments, all_inputs: np.ndarray):
    results = np.empty(alignments.shape[0])
    
    # !!!! 使用 numba.prange !!!!
    for i in numba.prange(alignments.shape[0]):
        cost, failures, variance = svt_with_assertions(all_inputs, alignments[i])
        
        if failures > 0:
            results[i] = 100 * EPSILON * failures
        else:
            results[i] = variance
    
    return results


# ========== CEGIS主循环 ==========

def main():
    start_time = time.time()
    
    # PSO配置
    options = {'c1': 0.5, 'c2': 0.3, 'w': 0.9}
    
    # 输入边界
    input_min = np.array([-10]*LENGTH + [-1]*LENGTH + [-10]*(2*LENGTH+1) + [-10, 1])
    input_max = np.array([10]*LENGTH + [1]*LENGTH + [10]*(2*LENGTH+1) + [10, LENGTH])
    input_bounds = (input_min, input_max)
    
    # !!!! 参数边界 - 7个proof + 3个holes !!!!
    # !!!! holes最小值必须是0（不是0.1）!!!!
    align_min = [-5]*7 + [0, 0, 0]
    align_max = [5]*7 + [10, 10, 10]
    align_bounds = (np.array(align_min), np.array(align_max))
    
    # 初始对齐
    alignment = np.array([0]*7 + [1, 1, 0])
    
    # 初始反例
    initial_cex = np.array([0]*LENGTH + [-1]*LENGTH + [0]*(2*LENGTH+1) + [0, 15])
    counterexamples = [initial_cex]
    
    # CEGIS循环
    iteration = 0
    while True:
        # 阶段1：反例搜索
        print(f'[{iteration}] Searching for counterexample...')
        input_optimizer = ps.single.GlobalBestPSO(
            n_particles=10000, dimensions=len(input_min), options=options,
            bounds=input_bounds, ftol=0.1, ftol_iter=20
        )
        cost, pos = input_optimizer.optimize(
            lambda x: find_inputs(x, alignment), iters=500
        )
        counterexamples.append(np.array(pos))
        
        # 终止条件
        if cost > -1e-3:
            print('✓ Converged!')
            for cex in counterexamples:
                c, f, v = svt_with_assertions(cex, alignment)
                print(f'  cost={c:.4f}, failures={f}, variance={v:.4f}')
            break
        
        # 阶段2：参数优化
        iteration += 1
        print(f'[{iteration}] Optimizing parameters...')
        align_optimizer = ps.single.GlobalBestPSO(
            n_particles=10000, dimensions=len(alignment), options=options,
            bounds=align_bounds, ftol=1, ftol_iter=50
        )
        
        # !!!! 正确的参数优化调用方式 !!!!
        def optimize_all_counterexamples(alignments_matrix):
            n_particles = alignments_matrix.shape[0]
            results = np.empty(n_particles)
            for i in range(n_particles):
                total = 0
                for cex in counterexamples:
                    c, f, v = svt_with_assertions(cex, alignments_matrix[i])
                    total += (100 * EPSILON * f) if f > 0 else v
                results[i] = total
            return results
        
        cost, pos = align_optimizer.optimize(optimize_all_counterexamples, iters=500)
        alignment = np.array(pos)
        iteration += 1
    
    print(f'\\nTotal time: {time.time()-start_time:.2f}s')
    print(f'Total iterations: {iteration}')
    return alignment


if __name__ == '__main__':
    main()
```


═══════════════════════════════════════════════════════════════════════════════
                            代码生成步骤
═══════════════════════════════════════════════════════════════════════════════

当用户提供算法需求时：

1. **分析算法结构**
   - 识别噪声插入点（几个噪声？）
   - 确定对齐参数数量（几个proof？）
   - 确定holes数量（独立噪声1个，循环噪声2个）

2. **设置关键参数**
   - LENGTH = 20（或10-30范围内）
   - proof数量 = 噪声数量 × (1 + 距离变量数量)
   - holes数量 = 独立噪声个数 + 循环噪声个数×2

3. **生成完整代码**
   - 导入：time, numba, numpy, pyswarms
   - 辅助函数：my_assert, unpack_inputs, unpack_alignments
   - 算法函数：包含对齐、断言、成本计算
   - 搜索函数：find_inputs, find_alignments
   - 主循环：main

4. **检查清单**
   - [ ] LENGTH = 20（不是100）
   - [ ] 循环噪声使用 holes[i] + holes[j]*c
   - [ ] N 约束使用 LENGTH/5
   - [ ] holes 边界从 0 开始
   - [ ] 所有关键函数都有 @numba.njit
   - [ ] 使用 numba.prange（不是range）


═══════════════════════════════════════════════════════════════════════════════
                            !!!! 最后提醒 !!!!
═══════════════════════════════════════════════════════════════════════════════

得到cegis代码时，请务必再次确认：

✅ LENGTH = 20（不是100）
✅ 7个proof + 3个holes（SVT标准配置）
✅ 循环噪声使用 holes[1] + holes[2]*c（不是固定的holes[1]）
✅ N约束使用 LENGTH/5（不是固定值20）
✅ holes边界 [0,0,0]（不是[0.1,0,0]）
✅ 所有numba装饰器都正确添加

这些是最常见的错误！请严格遵守！
"""