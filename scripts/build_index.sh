source .env
# generate graph index for SWE-bench_Lite
python src/crypto_agent/toolkits/code_search/dependency_graph/batch_build_graph.py \
    --repo_path ${REPO_PATH} \
    --index_dir ${INDEX_PATH} \
    --num_processes 10

python src/crypto_agent/toolkits/code_search/repo_index/build_bm25_index.py \
    --repo_path ${REPO_PATH} \
    --index_dir ${INDEX_PATH} \
    --num_processes 10