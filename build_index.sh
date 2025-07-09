export PYTHONPATH=$PYTHONPATH:$(pwd)

# generate graph index for SWE-bench_Lite
python dependency_graph/batch_build_graph.py \
    --repo_path /home/nss-marker/NssMPCwithAI/NssMPClib/codeAgent/ \
    --index_dir /home/nss-marker/NssMPCwithAI/LocAgent/index_instance \
    --num_processes 10

python repo_index/build_bm25_index.py \
    --repo_path /home/nss-marker/NssMPCwithAI/NssMPClib/codeAgent/ \
    --index_dir /home/nss-marker/NssMPCwithAI/LocAgent/index_instance \
    --num_processes 10