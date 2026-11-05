from __future__ import annotations

import argparse
import json
import math
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from crypto_agent_domain.report.domain.material_extraction import BM25Index
from crypto_agent_domain.report.integrations import build_default_report_client_provider


@dataclass(frozen=True, slots=True)
class Concept:
    concept_id: str
    queries: tuple[str, ...]
    relevant: tuple[str, ...]
    hard_negatives: tuple[str, ...]


CONCEPTS = (
    Concept("system_name", ("被测信息系统名称", "本次评估对象叫什么", "系统全称是什么", "信息系统名称"),
            ("本次密码应用安全性评估对象为海州市政务服务协同管理系统。", "被测系统全称：临江市医疗保障综合业务平台。", "评估范围内的信息系统名称为青岭市公共资源交易平台。"),
            ("本文档未填写被测系统名称。", "系统名称字段将在现场访谈后补充。")),
    Concept("deployment", ("系统部署环境", "平台部署在哪里", "生产环境位置", "系统运行环境"),
            ("业务平台部署在海州市电子政务云生产区。", "该系统运行于政务外网数据中心核心机房。", "生产系统采用两地三中心部署架构。"),
            ("测试环境由开发团队自行维护。", "文档描述了部署流程但没有给出部署位置。")),
    Concept("main_function", ("系统主要功能", "平台提供哪些业务能力", "核心业务功能", "这个系统是做什么的"),
            ("平台提供事项受理、材料流转、进度查询和统一身份认证服务。", "系统主要承担医保参保管理、费用结算和基金监管。", "核心功能包括项目登记、在线开评标和交易结果公示。"),
            ("功能测试由第三方团队执行。", "本节只说明功能模块需要进一步确认。")),
    Concept("unit_name", ("被测单位名称", "系统建设单位是谁", "运营单位全称", "被评估单位"),
            ("系统建设和运营单位为海州市大数据管理中心。", "被测单位全称为临江市医疗保障局。", "平台责任单位是青岭市公共资源交易中心。"),
            ("被测单位联系人尚未确定。", "单位名称需要以营业执照为准。")),
    Concept("cloud", ("是否依赖云平台", "使用了哪个政务云", "云平台依赖情况", "系统是不是云上部署"),
            ("该系统依托海州政务云运行，属于云上部署的信息系统。", "业务平台使用临江政务云提供的计算和存储资源。", "系统未依赖外部云平台，部署在自建机房。"),
            ("云平台评估报告未随材料提交。", "文档讨论了云计算概念但未说明本系统是否上云。")),
    Concept("filing", ("定级备案状态", "等级保护备案情况", "系统定了几级", "网络安全等级备案"),
            ("系统已完成网络安全等级保护三级定级备案。", "该平台按照第三级信息系统完成备案。", "被测系统尚未完成等级保护定级。"),
            ("备案证明扫描件需要后续补充。", "本段是等级保护制度介绍，不代表系统已经备案。")),
    Concept("users", ("服务用户数量", "注册用户规模", "系统有多少用户", "用户总数"),
            ("当前实名注册用户共计 12860 人。", "系统服务用户数量约为 8300 人。", "平台现有注册主体 4200 个。"),
            ("用户数量统计口径正在调整。", "管理员用户由运维部门负责管理。")),
    Concept("products", ("密码产品数量", "有多少台密码设备", "取得认证的密码产品", "密码产品部署情况"),
            ("共部署 6 台密码设备，其中 6 台均取得商用密码产品认证证书。", "系统使用 4 台密码产品，全部通过认证。", "平台配置 5 台密码设备，其中 4 台具有有效认证证书。"),
            ("密码产品证书复印件单独归档。", "本节说明密码产品采购流程，没有给出数量。")),
    Concept("running", ("系统是否正式运行", "平台上线时间", "是否已经投产", "运行状态"),
            ("平台已正式上线运行，投产日期为 2025 年 3 月 18 日。", "系统于 2024 年 11 月投入生产。", "当前平台仍处于试运行阶段。"),
            ("运行维护制度每年修订。", "上线审批记录未包含具体投产日期。")),
    Concept("assessment", ("等级保护测评状态", "等保测评结果", "是否完成网络安全测评", "最近一次测评结论"),
            ("该系统已完成年度等级保护测评，结论为良。", "系统正在开展本年度网络安全等级测评。", "被测平台尚未进行等级保护测评。"),
            ("测评机构资质证书已归档。", "材料提到了测评计划，但没有测评结果。")),
    Concept("business", ("承载业务情况", "系统支撑什么业务", "主要业务场景", "业务范围"),
            ("系统承载市级政务服务事项的网上申报、审批协同与结果送达业务。", "平台支撑医保参保、结算审核和基金风险监测。", "系统承载工程建设和政府采购项目的电子化交易业务。"),
            ("业务连续性预案每年演练。", "业务部门负责确认测评范围。")),
    Concept("topology", ("网络拓扑情况", "系统网络区域如何划分", "网络边界结构", "网络架构"),
            ("网络划分为互联网接入区、应用服务区和数据区，各区域通过安全设备隔离。", "系统由接入区、业务区和数据库区组成。", "网络包括互联网服务区、核心业务区和运维管理区。"),
            ("网络拓扑图作为附件提供。", "网络设备巡检每季度进行一次。")),
    Concept("important_data", ("系统重要数据", "哪些数据需要重点保护", "重要数据存储位置", "敏感业务数据"),
            ("重要数据包括用户身份信息和审批材料，统一加密存储于业务数据库。", "医保结算记录和参保人身份信息属于系统重要数据。", "交易主体信息、投标文件和评审结果属于重要数据。"),
            ("数据分类分级制度已经发布。", "本段只说明数据备份要求。")),
    Concept("servers", ("服务器资产", "应用服务器型号数量", "计算设备清单", "系统使用哪些服务器"),
            ("应用集群由 8 台鲲鹏服务器组成，操作系统为麒麟 V10。", "业务区部署 6 台浪潮 NF5280M6 服务器。", "平台使用 10 台虚拟化计算节点承载应用。"),
            ("服务器账号使用堡垒机统一管理。", "资产清单模板包含服务器字段但尚未填写。")),
    Concept("database", ("数据库管理系统", "数据库名称和版本", "核心数据库部署", "使用什么数据库"),
            ("核心业务数据库采用 OceanBase 4.2，部署于政务云数据区。", "系统使用达梦数据库 DM8。", "交易数据存储在 PostgreSQL 14 集群。"),
            ("数据库账号每季度复核。", "数据库版本需要等待厂商确认。")),
)

GENERIC_NOISE = (
    "项目组召开启动会议，确认测评范围和人员分工。",
    "机房执行双人进出制度，访客需要登记。",
    "防火墙策略每季度复核并归档变更记录。",
    "日志平台保留设备运行日志不少于六个月。",
    "备份任务每日执行，恢复演练按年度计划开展。",
    "管理员通过堡垒机访问服务器。",
    "应用上线前完成代码审查和漏洞扫描。",
    "网络边界策略遵循最小权限原则。",
    "数据库账号按岗位授权并定期审计。",
    "密码管理制度规定密钥申请、分发、更新和销毁流程。",
    "视频监控覆盖机房出入口。",
    "测评资料包括制度文件、资产清单和访谈记录。",
    "应急预案每年组织演练。",
    "安全管理部门负责协调安全检查。",
    "本段同时出现系统、用户、产品、网络和数据库等通用词，但不提供字段事实。",
)


def _cosine(left: list[float], right: list[float]) -> float:
    numerator = sum(a * b for a, b in zip(left, right, strict=True))
    denominator = math.sqrt(sum(a * a for a in left)) * math.sqrt(sum(b * b for b in right))
    return numerator / denominator if denominator else 0.0


def _rank_metrics(rankings: dict[str, list[str]], relevant: dict[str, set[str]]) -> dict[str, float]:
    metrics: dict[str, float] = {}
    for k in (1, 3, 5, 10):
        metrics[f"recall_at_{k}"] = sum(
            bool(set(ranking[:k]) & relevant[case_id]) for case_id, ranking in rankings.items()
        ) / len(rankings)
    reciprocal = []
    ndcg = []
    for case_id, ranking in rankings.items():
        ranks = [index for index, item in enumerate(ranking, start=1) if item in relevant[case_id]]
        reciprocal.append(1.0 / min(ranks) if ranks else 0.0)
        dcg = sum(1.0 / math.log2(rank + 1) for rank in ranks if rank <= 10)
        ideal = sum(1.0 / math.log2(rank + 1) for rank in range(1, min(10, len(relevant[case_id])) + 1))
        ndcg.append(dcg / ideal if ideal else 0.0)
    metrics["mrr"] = sum(reciprocal) / len(reciprocal)
    metrics["ndcg_at_10"] = sum(ndcg) / len(ndcg)
    return metrics


def _weighted_rrf(
    dense: list[str], sparse: list[str], *, dense_weight: float, sparse_weight: float,
    rank_constant: int, top_k: int,
) -> list[str]:
    scores: dict[str, float] = {}
    best: dict[str, int] = {}
    for weight, ranking in ((dense_weight, dense[:top_k]), (sparse_weight, sparse[:top_k])):
        for rank, document_id in enumerate(ranking, start=1):
            scores[document_id] = scores.get(document_id, 0.0) + weight / (rank_constant + rank)
            best[document_id] = min(best.get(document_id, rank), rank)
    return sorted(scores, key=lambda item: (-scores[item], best[item], item))


def _case_ids(concepts: Iterable[Concept]) -> set[str]:
    return {f"{concept.concept_id}:{index}" for concept in concepts for index in range(len(concept.queries))}


def evaluate() -> dict[str, object]:
    documents: dict[str, str] = {}
    relevant_by_concept: dict[str, set[str]] = {}
    for concept in CONCEPTS:
        relevant_ids = set()
        for index, text in enumerate(concept.relevant):
            document_id = f"relevant:{concept.concept_id}:{index}"
            documents[document_id] = text
            relevant_ids.add(document_id)
        relevant_by_concept[concept.concept_id] = relevant_ids
        for index, text in enumerate(concept.hard_negatives):
            documents[f"hard-negative:{concept.concept_id}:{index}"] = text
    for index, text in enumerate(GENERIC_NOISE):
        documents[f"noise:{index}"] = text

    cases = [(f"{concept.concept_id}:{index}", concept.concept_id, query)
             for concept in CONCEPTS for index, query in enumerate(concept.queries)]
    relevant = {case_id: relevant_by_concept[concept_id] for case_id, concept_id, _ in cases}
    document_ids = list(documents)
    bm25 = BM25Index(list(documents.items()))

    sparse_started = time.perf_counter()
    sparse = {case_id: [item.document_id for item in bm25.search(query, limit=len(documents))]
              for case_id, _, query in cases}
    sparse_latency = time.perf_counter() - sparse_started

    provider = build_default_report_client_provider()
    embedding = provider.build_dashscope_embedding_model()
    embedding_started = time.perf_counter()
    document_vectors = embedding.embed_documents([documents[item] for item in document_ids])
    query_vectors = embedding.embed_queries([query for _, _, query in cases])
    embedding_latency = time.perf_counter() - embedding_started
    dense: dict[str, list[str]] = {}
    for (case_id, _, _), query_vector in zip(cases, query_vectors, strict=True):
        dense[case_id] = [item[0] for item in sorted(
            zip(document_ids, document_vectors, strict=True),
            key=lambda item: (-_cosine(query_vector, item[1]), item[0]),
        )]

    dev_ids = _case_ids(CONCEPTS[:10])
    test_ids = _case_ids(CONCEPTS[10:])
    grid = [(dw, sw, rc, top_k) for dw in (1.0, 1.5, 2.0, 3.0)
            for sw in (0.5, 1.0, 1.5) for rc in (10, 30, 60) for top_k in (10, 20, 40)]
    best_config = None
    best_score = None
    best_rankings: dict[str, list[str]] = {}
    for dense_weight, sparse_weight, rank_constant, top_k in grid:
        rankings = {case_id: _weighted_rrf(
            dense[case_id], sparse[case_id], dense_weight=dense_weight, sparse_weight=sparse_weight,
            rank_constant=rank_constant, top_k=top_k,
        ) for case_id, _, _ in cases}
        dev_metrics = _rank_metrics({key: rankings[key] for key in dev_ids}, relevant)
        score = (dev_metrics["mrr"], dev_metrics["recall_at_1"], dev_metrics["ndcg_at_10"])
        if best_score is None or score > best_score:
            best_score = score
            best_config = {
                "dense_weight": dense_weight,
                "sparse_weight": sparse_weight,
                "rank_constant": rank_constant,
                "top_k": top_k,
            }
            best_rankings = rankings
    assert best_config is not None

    def subset(rankings: dict[str, list[str]], ids: set[str]) -> dict[str, list[str]]:
        return {key: rankings[key] for key in ids}

    return {
        "dataset": "semi-synthetic/report-field-retrieval-v2",
        "concept_count": len(CONCEPTS),
        "query_count": len(cases),
        "document_count": len(documents),
        "split": {"development_queries": len(dev_ids), "test_queries": len(test_ids)},
        "latency_seconds": {"bm25_all_queries": sparse_latency, "embedding_documents_and_queries": embedding_latency},
        "selected_hybrid_config": best_config,
        "development": {
            "bm25": _rank_metrics(subset(sparse, dev_ids), relevant),
            "dense": _rank_metrics(subset(dense, dev_ids), relevant),
            "weighted_rrf": _rank_metrics(subset(best_rankings, dev_ids), relevant),
        },
        "test": {
            "bm25": _rank_metrics(subset(sparse, test_ids), relevant),
            "dense": _rank_metrics(subset(dense, test_ids), relevant),
            "weighted_rrf": _rank_metrics(subset(best_rankings, test_ids), relevant),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Expanded retrieval benchmark with dev/test tuning")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = evaluate()
    rendered = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
