from __future__ import annotations

import argparse
import json
import math
import time
from dataclasses import dataclass
from pathlib import Path

from crypto_agent_domain.report.domain.material_extraction import BM25Index, reciprocal_rank_fusion
from crypto_agent_domain.report.integrations import build_default_report_client_provider


@dataclass(frozen=True, slots=True)
class RetrievalCase:
    case_id: str
    query: str
    relevant_text: str


CASES = (
    RetrievalCase("system_name", "信息系统名称 被测系统名称", "本次测评对象为海州市政务服务协同管理系统。"),
    RetrievalCase("deployment", "系统部署环境 部署位置", "业务平台部署在海州市电子政务云生产区，采用双可用区架构。"),
    RetrievalCase("main_function", "系统主要功能 业务功能", "平台提供事项受理、材料流转、进度查询和统一身份认证服务。"),
    RetrievalCase("unit_name", "被测单位名称 单位全称", "系统建设和运营单位为海州市大数据管理中心。"),
    RetrievalCase("cloud", "是否依赖云平台 云平台名称", "该系统依托海州政务云运行，属于云上部署的信息系统。"),
    RetrievalCase("filing", "定级备案状态 等级保护备案", "系统已完成网络安全等级保护三级定级备案。"),
    RetrievalCase("users", "服务用户数量 用户规模", "当前实名注册用户共计 12860 人。"),
    RetrievalCase("products", "密码产品数量 产品认证证书", "共部署 6 台密码设备，其中 6 台均取得商用密码产品认证证书。"),
    RetrievalCase("running", "系统是否运行 上线时间", "平台已正式上线运行，投产日期为 2025 年 3 月 18 日。"),
    RetrievalCase("assessment", "网络安全等级测评状态 测评结果", "该系统已完成年度等级保护测评，结论为良。"),
    RetrievalCase("business", "承载业务情况 业务描述", "系统承载市级政务服务事项的网上申报、审批协同与结果送达业务。"),
    RetrievalCase("topology", "网络拓扑 网络区域 边界", "网络划分为互联网接入区、应用服务区和数据区，各区域通过安全设备隔离。"),
    RetrievalCase("important_data", "系统重要数据 数据存储", "重要数据包括用户身份信息和审批材料，统一加密存储于业务数据库。"),
    RetrievalCase("servers", "服务器资产 设备型号", "应用集群由 8 台鲲鹏服务器组成，操作系统为麒麟 V10。"),
    RetrievalCase("database", "数据库管理系统 名称版本", "核心业务数据库采用 OceanBase 4.2，部署于政务云数据区。"),
)

NOISE = (
    "项目组召开启动会议，确认了测评范围、人员分工和进度计划。",
    "机房执行双人进出制度，访客进入前需要登记并由专人陪同。",
    "防火墙策略每季度复核一次，变更记录由运维负责人归档。",
    "日志平台保留设备运行日志，但本段未描述具体业务系统信息。",
    "备份任务每日执行，恢复演练按照年度计划开展。",
    "管理员使用堡垒机访问服务器，远程运维通道采用加密协议。",
    "应用上线前完成代码审查和漏洞扫描，并保留整改记录。",
    "网络边界部署访问控制设备，安全策略遵循最小权限原则。",
    "数据库账号按岗位授权，离职人员账号由管理员及时停用。",
    "密码管理制度规定了密钥申请、分发、更新和销毁流程。",
    "视频监控覆盖机房出入口，录像保存期限符合内部制度要求。",
    "测评资料包含制度文件、资产清单、网络图和访谈记录。",
    "应急预案每年组织演练，演练结果形成书面总结。",
    "安全管理部门负责协调系统建设、运行和安全检查工作。",
    "本段包含系统、用户、产品、网络和数据库等通用词，但不提供目标字段事实。",
)


def _cosine(left: list[float], right: list[float]) -> float:
    numerator = sum(a * b for a, b in zip(left, right, strict=True))
    denominator = math.sqrt(sum(a * a for a in left)) * math.sqrt(sum(b * b for b in right))
    return numerator / denominator if denominator else 0.0


def _metrics(rankings: dict[str, list[str]], relevant: dict[str, str]) -> dict[str, float]:
    reciprocal_ranks: list[float] = []
    result: dict[str, float] = {}
    for k in (1, 3, 5, 10):
        hits = sum(relevant[case_id] in ranking[:k] for case_id, ranking in rankings.items())
        result[f"recall_at_{k}"] = hits / len(rankings)
    for case_id, ranking in rankings.items():
        try:
            rank = ranking.index(relevant[case_id]) + 1
        except ValueError:
            reciprocal_ranks.append(0.0)
        else:
            reciprocal_ranks.append(1.0 / rank)
    result["mrr"] = sum(reciprocal_ranks) / len(reciprocal_ranks)
    return result


def evaluate(*, use_embeddings: bool = True) -> dict[str, object]:
    documents = {f"relevant:{case.case_id}": case.relevant_text for case in CASES}
    documents.update({f"noise:{index:02d}": text for index, text in enumerate(NOISE)})
    document_ids = list(documents)
    relevant = {case.case_id: f"relevant:{case.case_id}" for case in CASES}
    bm25 = BM25Index(list(documents.items()))

    started = time.perf_counter()
    sparse_rankings = {
        case.case_id: [item.document_id for item in bm25.search(case.query, limit=len(documents))]
        for case in CASES
    }
    sparse_seconds = time.perf_counter() - started
    payload: dict[str, object] = {
        "dataset": "semi-synthetic/report-field-retrieval-v1",
        "case_count": len(CASES),
        "document_count": len(documents),
        "bm25": {**_metrics(sparse_rankings, relevant), "latency_seconds": sparse_seconds},
    }
    if not use_embeddings:
        return payload

    provider = build_default_report_client_provider()
    embedding = provider.build_dashscope_embedding_model()
    started = time.perf_counter()
    document_vectors = embedding.embed_documents([documents[item] for item in document_ids])
    query_vectors = embedding.embed_queries([case.query for case in CASES])
    embedding_seconds = time.perf_counter() - started
    dense_rankings: dict[str, list[str]] = {}
    hybrid_rankings: dict[str, list[str]] = {}
    for case, query_vector in zip(CASES, query_vectors, strict=True):
        dense = sorted(
            zip(document_ids, document_vectors, strict=True),
            key=lambda item: (-_cosine(query_vector, item[1]), item[0]),
        )
        dense_ids = [item[0] for item in dense]
        dense_rankings[case.case_id] = dense_ids
        hybrid_rankings[case.case_id] = [
            item.segment_id
            for item in reciprocal_rank_fusion(
                [dense_ids, sparse_rankings[case.case_id]], limit=len(documents)
            )
        ]
    payload["dense"] = _metrics(dense_rankings, relevant)
    payload["hybrid_rrf"] = _metrics(hybrid_rankings, relevant)
    payload["embedding_latency_seconds"] = embedding_seconds
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="BM25, dense and hybrid retrieval ablation")
    parser.add_argument("--offline", action="store_true", help="Skip the external embedding API")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = evaluate(use_embeddings=not args.offline)
    rendered = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
