cd "$(dirname "$0")"
[ -f .env ] || { printf "Paste your PARAM API key: "; read -r k; echo "PARAM_API_KEY=$k" > .env; }
python3 server.py
