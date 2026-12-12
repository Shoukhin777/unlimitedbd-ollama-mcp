# UnlimitedBD Ollama MCP

Created and owned by Shoukhin.

Inspect installed and currently loaded Ollama models and server version through read-only MCP tools.

## Install and use

Create a new Python virtual environment and install the pinned SDK using `python -m pip install -r requirements.txt`. Test the synthetic fixture first. The program speaks MCP over stdio, not HTTP.

```sh
python server.py --fixture example-fixture.json
python -m unittest -v
```

For an authorized real deployment, replace the fixture option with --origin with the operator-selected root origin; use HTTPS with valid certificates for remote services. Do not put secrets in command-line arguments, source code or repository files. Configure only a least-privilege read-only account and trust the client that launches the server. No redirect following or remote listener is implemented.

## Tools

- `read_ollama_version`: Read the Ollama version. No arguments.
- `list_installed_models`: List model names and declared stored bytes. No arguments.
- `list_running_models`: List currently loaded models and declared VRAM bytes. No arguments.

## AI integration

Input: Operator-selected Ollama root origin, optional reverse-proxy bearer token through OLLAMA_ACCESS_TOKEN, or synthetic API responses.

Output: Version, installed model name/size inventory, and running model name/size/VRAM observations.

Limitations: Only GET /api/version, /api/tags and /api/ps. No prompts, generation, model pulls, model deletion, model loading or arbitrary endpoints. Model names may reveal local inventory. Remote origins require valid HTTPS; default Ollama loopback endpoints may use HTTP. Does not claim live GPU utilization or model quality.

Core tests include synthetic fixtures and fixed-method/endpoint policy. Full MCP protocol tests require the pinned SDK. Read-only annotations are advisory. No live production deployment or hosted ChatGPT/Claude connection has been provisioned. Do not publish local diagnostics or access secrets.

[project-metadata.json](project-metadata.json) · [llms.txt](llms.txt)

## Search topics

#Mcp #Ollama #LocalAi #Llm #ModelMonitoring #Inference #Python #UnlimitedbdLabs #Automation #OpenSource

## License

MIT. See LICENSE. The SDK and its dependencies retain their licenses.
