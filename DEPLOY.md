# Deploying

## 1. Push the model to the Hugging Face Hub (from Colab)
Uncomment the last cell of the notebook, log in with a *write* token, and push to
`YOUR_USERNAME/banking77-distilbert`.

## 2. Hugging Face Space (Docker)
1. huggingface.co > New Space > SDK: **Docker** > Blank.
2. Add a `README.md` header to the Space repo:
   ```
   ---
   title: Ticket Assistant
   sdk: docker
   app_port: 7860
   ---
   ```
3. Space > Settings > **Variables**: `MODEL_DIR = YOUR_USERNAME/banking77-distilbert`
   Space > Settings > **Secrets**: `ANTHROPIC_API_KEY` (optional; without it the app returns the top KB article).
4. Push this repo to the Space:
   ```bash
   git remote add space https://huggingface.co/spaces/YOUR_USERNAME/ticket-assistant
   git push space main
   ```
5. Open `https://YOUR_USERNAME-ticket-assistant.hf.space/docs`.

## Render alternative
New Web Service > connect GitHub repo > Runtime: Docker > add the same env vars.
Free instances sleep when idle, so expect a slow first request.
