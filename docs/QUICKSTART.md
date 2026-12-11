# Start the planner

## Windows

1. Download and extract the project ZIP (or clone the repository).
2. Double-click `launch.cmd`. It uses Python 3 through the Windows launcher, a bundled local runtime if present, or your installed Python.
3. Keep the terminal window open. The app opens at **http://127.0.0.1:8765**. Use that exact address rather than `localhost`.
4. Open **Explore evidence**, choose a sample question, and keep **Evidence search** selected. This needs no API key or paid call.

On any operating system with Python 3.10+: run `python app.py` from the project folder. If port 8765 is in use, `python app.py --port 8766` opens the alternate address.

## Enable generative AI

1. Use an existing OpenAI API key or create one at https://platform.openai.com/api-keys in the same funded organisation.
2. In the local planner select **AI connection**. Paste the key into the masked field and choose **Connect locally**. Do not paste the key into chat, a source file or GitHub.
3. Under **Explore evidence**, select **AI synthesis** and ask the payroll question.
4. Inspect the answer, its quotations and missing evidence. The first successful response tests actual account/model access; the connected-key indicator alone does not.
5. Repeat for migration and procurement. Test: "What purchase price has the buyer agreed?" The appropriate response is insufficient evidence.

The project has a USD 3 application usage budget. Connecting the key does not itself incur a call. Keep `.runtime/budget.json` intact across restarts. Disconnect clears the key from server memory. Stopping the app also clears it; you will need to reconnect after restarting.

## If the app cannot reach the API

Check account/model access, credit balance and ordinary internet connectivity. Do not disable corporate or computer security protections. Some managed execution workspaces block network access; run the downloaded app normally on your own computer or ask your administrator for approved access. Do not repeatedly retry: an uncertain failure reserves its cost allowance. The offline evidence and planning features remain available.

## Verify the project

```
python -m unittest discover -s tests -v
python evaluate.py
```

To regenerate authored documents and CSV register: `python build_case.py`. This does not replace local reviews. To rebuild reports, first install the optional dependency with `python -m pip install -r requirements.txt`, then run `python build_report.py`.

## Publishing

Publish source files, synthetic documents, docs, tests and selected outputs only. Exclude `.runtime/`, `.env*`, credentials, private resumes and caches. `.gitignore` is provided, but a manual browser upload still requires selecting the correct files. A public repository is a code portfolio, not a publicly hosted AI service. Review the validation report before describing the live model as tested.
