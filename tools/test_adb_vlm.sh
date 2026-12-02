# Test rapido: adb via USB + VLM locale (solo localhost, niente rete esterna)
set -e
echo "== adb devices =="
if command -v adb >/dev/null 2>&1; then
  adb devices
else
  echo "adb non trovato: scarica Android platform-tools e aggiungi a PATH (vedi docs/setup-vlm-catalina.md)"
  exit 1
fi
echo ""
echo "== VLM locale 127.0.0.1:8080 =="
curl -s -m 5 http://127.0.0.1:8080/health && echo "  <- /health OK" || \
curl -s -m 5 http://127.0.0.1:8080/v1/models | head -c 300; echo ""
echo "Fatto. Se adb mostra un device e il VLM risponde, la V2 offline puo partire."
