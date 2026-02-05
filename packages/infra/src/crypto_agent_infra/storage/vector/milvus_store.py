import functools
import hashlib
import logging
import time
from typing import Any, Dict, List, Optional, Union

from langchain_core.embeddings import Embeddings
from langchain_milvus import Milvus
from pymilvus import (
    Collection,
    CollectionSchema,
    DataType,
    FieldSchema,
    connections,
    utility,
)

from .base import CollectionConfig, VectorIndexType, VectorSearchResult, VectorStore

logger = logging.getLogger(__name__)


# 日志装饰器
def trace_operation(func):
    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):
        start_time = time.perf_counter()
        try:
            result = func(self, *args, **kwargs)
            duration = (time.perf_counter() - start_time) * 1000
            logger.info(f"操作: {func.__name__} | 耗时: {duration:.2f}ms | 状态: 成功")
            return result
        except Exception as e:
            duration = (time.perf_counter() - start_time) * 1000
            logger.error(
                f"操作: {func.__name__} | 耗时: {duration:.2f}ms | 状态: 失败 | 错误: {e}"
            )
            raise

    return wrapper


class MilvusVectorStore(VectorStore):
    def __init__(
        self, uri: str, db_name: str, user: str, pwd: str, auto_connect: bool = True
    ):
        self.uri = uri
        self.db_name = db_name
        self.user = user
        self.pwd = pwd
        conn_key = f"{uri}-{db_name}"
        self.alias = f"conn_{hashlib.md5(conn_key.encode()).hexdigest()[:8]}"

        # 自动连接
        if auto_connect:
            self._ensure_connected()
        logger.info("VectorStore 初始化完成")
        logger.info(f"配置: {uri} / {db_name}")
        logger.info(f"别名: {self.alias}")

    def _ensure_connected(self):
        try:
            if not connections.has_connection(
                self.alias
            ):  # 使用 has_connection 检查更稳妥
                connections.connect(
                    alias=self.alias,
                    uri=self.uri,
                    db_name=self.db_name,
                    user=self.user,
                    password=self.pwd,
                )
                logger.info(f"已连接到 Milvus: {self.uri} / {self.db_name}")
        except Exception as e:
            logger.error(f"连接失败: {e}")
            raise

    @trace_operation
    def create_collection(self, config: CollectionConfig) -> bool:
        if self.collection_exists(config.name):
            logging.info(f"Collection {config.name} 已经存在了")
            return True

        # 两个固定字段必须要有(主键和向量，搜索用)
        fields = [
            FieldSchema(
                name="id", dtype=DataType.INT64, is_primary=True, auto_id=config.auto_id
            ),
            FieldSchema(
                name="vector", dtype=DataType.FLOAT_VECTOR, dim=config.dimension
            ),
        ]

        # 封装成字段schema对象
        schema = CollectionSchema(
            fields,
            description=config.description,
            enable_dynamic_field=config.enable_dynamic_field,
        )

        # 创建集合对象
        col = Collection(name=config.name, schema=schema, using=self.alias)

        # 创建索引
        index_params = {
            "metric_type": config.metric_type,
            "index_type": config.index_type,
            "params": {"nlist": 128}
            if "IVF" in config.index_type
            else {},  # 如果index_type不是IVF就不用聚类
        }

        if config.index_type == VectorIndexType.HNSW.value:
            index_params["params"] = {"M": 16, "efConstruction": 64}

        col.create_index(field_name="vector", index_params=index_params)

        return True

    @trace_operation
    def drop_collection(self, col_name: str) -> bool:
        if self.collection_exists(col_name):
            utility.drop_collection(col_name, using=self.alias)
            return True
        return False

    @trace_operation
    def insert(self, col_name: str, data: List[Dict]) -> List[Union[int, str]]:
        col = Collection(col_name, using=self.alias)
        res = col.insert(data)
        return res.primary_keys

    @trace_operation
    def search(
        self,
        col_name: str,
        vectors: List[List[float]],
        limit: int = 10,
        filter_expr: Optional[str] = None,
        output_fields: Optional[List[str]] = None,
        vector_field: str = "vector",
        **kwargs,
    ) -> List[List[VectorSearchResult]]:
        if output_fields is None:
            output_fields = ["*"]

        col = Collection(col_name, using=self.alias)
        col.load()

        search_params = {
            "metric_type": col.indexes[0].params["metric_type"],
            "params": kwargs.get("params", {}),
        }

        raw_res = col.search(
            data=vectors,
            anns_field=vector_field,
            param=search_params,
            limit=limit,
            expr=filter_expr,
            output_fields=output_fields,
        )

        final_results = []
        for hits in raw_res:
            single_query_results = []
            for hit in hits:
                # 提取 metadata（除去 vector 以外的所有字段）
                metadata = hit.to_dict().get("entity", {})
                single_query_results.append(
                    VectorSearchResult(
                        id=hit.id,
                        score=hit.score,
                        metadata=metadata,
                        vector=hit.to_dict().get("vector"),
                    )
                )
            final_results.append(single_query_results)
        return final_results

    @trace_operation
    def query(
        self,
        col_name: str,
        filter_expr: str,
        output_fields: Optional[List[str]] = None,
        limit: int = 100,
        **kwargs,
    ) -> List[Dict]:
        col = Collection(col_name, using=self.alias)
        col.load()
        if output_fields is None:
            output_fields = ["*"]
        return col.query(
            expr=filter_expr, output_fields=output_fields, limit=limit, **kwargs
        )

    @trace_operation
    def delete(self, col_name: str, filter_expr: str) -> bool:
        col = Collection(col_name, using=self.alias)
        col.delete(expr=filter_expr)
        return True

    @trace_operation
    def get_by_ids(self, col_name: str, ids: List[Union[int, str]]) -> List[Dict]:
        # Milvus 这里的查询表达式是 in [id1, id2]
        ids_str = ",".join([str(i) if isinstance(i, int) else f"'{i}'" for i in ids])
        expr = f"id in [{ids_str}]"
        return self.query(col_name, expr)

    @trace_operation
    def get_collection_stats(self, col_name: str) -> Dict[str, Any]:
        col = Collection(col_name, using=self.alias)
        return {
            "row_count": col.num_entities,
            "index_details": [i.to_dict() for i in col.indexes],
            "schema": col.schema.to_dict(),
        }

    @trace_operation
    def list_collections(self) -> List[str]:
        return utility.list_collections(using=self.alias)

    @trace_operation
    def collection_exists(self, col_name: str) -> bool:
        return utility.has_collection(col_name, using=self.alias)

    def get_langchain_client(
        self, col_name: str, embedding_model: Embeddings
    ) -> Milvus:
        connection_args = {
            "uri": self.uri,
            "token": f"{self.user}:{self.pwd}",  # 组合成 token
            "db_name": self.db_name,
        }

        # 初始化 LangChain 的 Milvus 实例
        # 这里会自动复用 pymilvus 底层的连接池，只要 connection_args 一致
        lc_milvus = Milvus(
            embedding_function=embedding_model,
            collection_name=col_name,
            connection_args=connection_args,
            auto_id=True,  # 通常 LangChain 场景下让它自动生成 ID
            primary_field="id",
            text_field="text",  # 你的数据中存文本的字段名
            vector_field="vector",
        )

        return lc_milvus
