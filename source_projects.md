### Source Projects

1. **Microsoft Data Formulator** (https://github.com/microsoft/data-formulator)
   - AI-powered iterative data visualization tool
   - React frontend + Python backend architecture
   - Uses LiteLLM for multi-provider LLM support
   - Stores API keys in `api-keys.env` configuration file
   - Runs on Flask (default: localhost:5000)

2. **Claude N Codex API Proxy** (https://github.com/jimmc414/claude_n_codex_api_proxy)
   - Universal HTTP/HTTPS proxy for routing API calls
   - Intercepts Anthropic/OpenAI API calls
   - Routes to local Claude Code CLI when API key is all 9s (e.g., "999999999999")
   - Maintains API format compatibility
   - Runs on localhost:8080 by default

3. **Technical Paper** (https://arxiv.org/abs/2408.16119)
   - "Data Formulator 2: Iterative Creation of Data Visualizations, with AI Transforming Data Along the Way"
   - Details system architecture, data transformation pipeline, and AI interaction model