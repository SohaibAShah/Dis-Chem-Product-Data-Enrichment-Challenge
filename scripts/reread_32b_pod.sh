set -e
cd /workspace/dischem
pip install -q -U 'transformers>=4.57,<5' accelerate 'bitsandbytes>=0.46'
which aria2c || (apt-get update -qq && apt-get install -y -qq aria2) >/dev/null 2>&1
m=Qwen3-VL-32B-Instruct; d=/workspace/models/$m; mkdir -p $d
curl -s https://huggingface.co/api/models/Qwen/$m/tree/main | python -c "import sys,json
for f in json.load(sys.stdin):
  p=f['path']
  if f['type']=='file' and not p.startswith('.') and not p.endswith('.md'): print('https://huggingface.co/Qwen/$m/resolve/main/'+p); print('  out='+p)" > /tmp/files.txt
echo downloading; aria2c -q -i /tmp/files.txt -d $d -x16 -s16 -j4 -c --file-allocation=none --max-tries=8; echo downloaded
HF_HUB_OFFLINE=1 python -u reread_32b_pod.py
