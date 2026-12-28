# Release guide

## Publishing

Configure origin and mirror as the two destination Git remotes. Run `bash scripts/sync.sh` after reviewing and committing changes on main. It preflights both destinations, pushes the same commit without force, then compares remote hashes. Separate pushes are not atomic. If one fails, fix access and rerun. No automatic background synchronization.

## Public sample deployment

[Try InterviewPilot on Hugging Face Spaces](https://huggingface.co/spaces/Krishna5T/interview-pilot-ai). The static demo uses fictional scenarios only. The private FastAPI service, upload forms and free-text answers are excluded. Choices stay in memory. The hosting platform receives normal site traffic. Documentation links open external sites.

Run `python -m scripts.build_demo` from the project environment to regenerate the sample branches and copy the report rules. Preview with `python -m http.server 8080 --bind 127.0.0.1 --directory demo`. Review the five files in demo before publishing. Never add real data to the fixtures.

To publish a public static Space from an authorized account, install huggingface_hub separately, run `hf auth login`, confirm the account using `hf auth whoami`, then run `python -m scripts.deploy_demo`. This creates or updates interview-pilot-ai under that account. Deployment is manual. To roll back, restore a known good demo folder and repeat publication.
