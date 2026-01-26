import logging
from typing import List, Dict, Any, Union, Optional
from pymilvus import connections, utility, FieldSchema, DataType, CollectionSchema, Collection
from .base import VectorStore, CollectionConfig, VectorSearchResult, VectorIndexType

logger = logging.getLogger(__name__)


class MilvusVectorStore(VectorStore):

    def __init__(self, host: str, port: str):
        connections.connect("default",host=host, port=port)

    def create_collection(self, config: CollectionConfig) -> bool:
        if self.collection_exists(config.name):
            logging.info(f"Collection {config.name} 已经存在了")
        # 两个固定字段必须要有(主键和向量，搜索用)
        fields = [
            FieldSchema(name="id",dtype=DataType.INT64,is_primary=True,auto_id=config.auto_id),
            FieldSchema(name="vector",dtype=DataType.FLOAT_VECTOR,dim=config.dimension)
        ]

        #封装成字段schema对象
        schema = CollectionSchema(
            fields,
            description=config.description,
            enable_dynamic_field=config.enable_dynamic_field
        )

        #创建集合对象
        col = Collection(name=config.name,schema=schema)

        #创建索引
        index_params = {
            "metric_type": config.metric_type,
            "index_type": config.index_type,
            "params": {"nlist": 128} if "IVF" in config.index_type else {} #如果index_type不是IVF就不用聚类
        }

        if config.index_type == VectorIndexType.HNSW.value:
            index_params["params"] = {"M": 16, "efConstruction": 64}

        col.create_index(
            field_name="vector",
            index_params=index_params
        )

        #加载到内存，只有加载到内存才能搜索
        col.load()
        return True


    def drop_collection(self, col_name: str) -> bool:
        if self.collection_exists(col_name):
            utility.drop_collection(col_name)
            return True
        return False

    def insert(self, col_name: str, data: List[Dict]) -> List[Union[int, str]]:
        col = Collection(col_name)
        res = col.insert(data)
        return res.primary_keys

    def search(self, col_name: str, vectors: List[List[float]], limit: int = 10, filter_expr: Optional[str] = None,
               output_fields: Optional[List[str]] = None, **kwargs) -> List[List[VectorSearchResult]]:
        if output_fields is None:
            output_fields = ["*"]

        col = Collection(col_name)
        col.load()

        search_params = {"metric_type": col.indexes[0].params["metric_type"], "params": kwargs.get("params", {})}

        raw_res = col.search(
            data=vectors,
            anns_field="vector",
            param=search_params,
            limit=limit,
            expr=filter_expr,
            output_fields=output_fields
        )

        final_results = []
        for hits in raw_res:
            single_query_results = []
            for hit in hits:
                # 提取 metadata（除去 vector 以外的所有字段）
                metadata = hit.to_dict().get("entity", {})
                single_query_results.append(VectorSearchResult(
                    id=hit.id,
                    score=hit.score,
                    metadata=metadata,
                    vector=hit.to_dict().get("vector")
                ))
            final_results.append(single_query_results)
        return final_results

    def query(self, col_name: str, filter_expr: str, output_fields: Optional[List[str]] = None, limit: int = 100,
              **kwargs) -> List[Dict]:
        col = Collection(col_name)
        if output_fields is None:
            output_fields = ["*"]
        return col.query(expr=filter_expr, output_fields=output_fields, limit=limit, **kwargs)

    def delete(self, collection: str, filter_expr: str) -> bool:
        col = Collection(collection)
        col.delete(expr=filter_expr)
        return True

    def get_by_ids(self, col_name: str, ids: List[Union[int, str]]) -> List[Dict]:
        # Milvus 这里的查询表达式是 in [id1, id2]
        ids_str = ",".join([str(i) if isinstance(i, int) else f"'{i}'" for i in ids])
        expr = f"id in [{ids_str}]"
        return self.query(col_name, expr)

    def get_collection_stats(self, col_name: str) -> Dict[str, Any]:
        col = Collection(col_name)
        return {
            "row_count": col.num_entities,
            "index_details": [i.to_dict() for i in col.indexes],
            "schema": col.schema.to_dict()
        }

    def list_collections(self) -> List[str]:
        return utility.list_collections()

    def collection_exists(self, col_name: str) -> bool:
        return utility.has_collection(col_name)
