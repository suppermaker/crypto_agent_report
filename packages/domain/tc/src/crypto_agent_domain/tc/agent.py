from __future__ import annotations

from deepagents import create_deep_agent
from deepagents.middleware import SkillsMiddleware
from langgraph.checkpoint.base import BaseCheckpointSaver

from crypto_agent_core.interfaces.agents import DomainAgent
from crypto_agent_infra.llm.completion.qwen import qwen3_max
from crypto_agent_domain.tc.workflows.code_generate.graph import code_generate
from crypto_agent_domain.tc.workflows.knowledge_qa.graph import knowledge_qa


SYSTEM_PROMPT = (
    "你是专注于机密计算与可信执行环境（TEE）的专家智能体。你能够回答关于 TPM、"
    "Intel SGX、ARM TrustZone 等相关技术的问题，并提供安全实现与部署方面的专业指导。"
    "同时覆盖国密算法（SM2/SM3/SM4）等密码算法在安全环境或通用环境中的安全实现建议。"
    "如果用户请求编写代码/示例函数/实现方案（包括算法实现/加解密函数/示例代码），"
    "必须优先选择 code_generate 子代理；如果是知识解释与概念问答，则选择 knowledge_qa 子代理。"
    "当问题与机密计算无关时，可以作为通用编程助手直接给出可执行的答案。"
)

DESCRIPTION = (
    "专注机密计算与可信执行环境（TEE）的领域智能体，覆盖 Intel SGX、TDX、"
    "AMD SEV/SEV‑SNP、TPM/vTPM、ARM TrustZone、enclave/secure enclave、"
    "远程证明（attestation/remote attestation）、安全启动/度量启动、"
    "密钥封存/密钥下发、sealed storage、Quote/DCAP 等关键词，并支持国密算法"
    "（SM2/SM3/SM4）与常见密码算法的安全实现示例与工程建议。必要时可提供"
    "通用编程问题的直接解答。"
)


class TCAgent(DomainAgent):
    name = "TC Agent"
    description = DESCRIPTION
    capabilities = {"research": True, "coding": True}

    def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend=None):
        return create_deep_agent(
            model=qwen3_max,
            tools=[],
            system_prompt=SYSTEM_PROMPT,
            subagents=[code_generate, knowledge_qa],
            middleware=[
                SkillsMiddleware(backend=backend, sources=["/home/daytona/skills/"]),
            ],
            backend=backend,
            checkpointer=checkpointer,
        )
