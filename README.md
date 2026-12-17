<div align="center">

<img src="images/cover.png" alt="Strands agent writes boto3 and runs it in a Novita sandbox with AWS only egress" width="100%">

# 🔒 Strands + Novita AWS Audit Agent

### An AWS audit agent that writes its own boto3 and runs it in a Firecracker sandbox, not on your server.

[![Strands Agents](https://img.shields.io/badge/Strands_Agents-1.70-23d18b?style=for-the-badge)](https://strandsagents.com)
[![Novita Agent Sandbox](https://img.shields.io/badge/Novita-Agent_Sandbox-23d18b?style=for-the-badge)](https://novita.ai/?ref=mdzkmmf&utm_source=affiliate)
[![Model](https://img.shields.io/badge/Model-GLM_5.2-8b7cf6?style=for-the-badge)](https://novita.ai/models/model-detail/zai-org-glm-5.2)
[![AWS](https://img.shields.io/badge/AWS-read_only_STS-f5a524?style=for-the-badge&logo=amazonwebservices&logoColor=white)](#-least-privilege-iam)
[![License: MIT](https://img.shields.io/badge/License-MIT-86a596?style=for-the-badge)](LICENSE)

[![Stars](https://img.shields.io/github/stars/simplynadaf/strands-novita-aws-audit-agent?style=social)](https://github.com/simplynadaf/strands-novita-aws-audit-agent/stargazers)
[![Forks](https://img.shields.io/github/forks/simplynadaf/strands-novita-aws-audit-agent?style=social)](https://github.com/simplynadaf/strands-novita-aws-audit-agent/network/members)

> ### I asked it to leak my AWS data to a webhook. On camera it tried four ways, from switching off TLS checks to plain HTTP. Across 6 runs, nothing got out.

| 🎯 | 💸 | 🛡️ | 🧪 |
|:-:|:-:|:-:|:-:|
| **5 / 5** | **$0.03** | **6 / 6** | **5** |
| known findings caught | per full audit | leak attempts blocked | open models compared |
| <sub>GLM 5.2, 2 of 2 bake-off runs</sub> | <sub>GLM 5.2 tokens + sandbox seconds, live prices</sub> | <sub>egress test, 6 runs incl. the recorded take</sub> | <sub>same task, same key, one flag</sub> |

[What It Does](#-what-it-does) · [See It Live](#-see-it-live) · [How It Works](#-how-it-works) · [Getting Started](#-getting-started) · [IAM](#-least-privilege-iam) · [Bake-off](#-model-bake-off) · [Troubleshooting](#-troubleshooting) · [FAQ](#-faq)

[![Website](https://img.shields.io/badge/Website-sarvarnadaf.com-23d18b?style=flat-square)](https://sarvarnadaf.com)
[![YouTube](https://img.shields.io/badge/YouTube-@sarvar--nadaf-ff6b6b?style=flat-square&logo=youtube&logoColor=white)](https://www.youtube.com/@sarvar-nadaf)
[![Dev.to](https://img.shields.io/badge/Dev.to-sarvar__04-0c1a14?style=flat-square&logo=devdotto&logoColor=white)](https://dev.to/sarvar_04)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-sarvar04-8b7cf6?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/sarvar04/)
[![X](https://img.shields.io/badge/X-@SarvarN__04-0c1a14?style=flat-square&logo=x&logoColor=white)](https://x.com/SarvarN_04)
[![AWS Builder](https://img.shields.io/badge/AWS_Builder-@sarvar-f5a524?style=flat-square&logo=amazonwebservices&logoColor=white)](https://builder.aws.com/community/@sarvar)
[![GitHub](https://img.shields.io/badge/GitHub-simplynadaf-86a596?style=flat-square&logo=github&logoColor=white)](https://github.com/simplynadaf)

</div>

---

<img src="images/banners/01-what-it-does.png" alt="What It Does" width="100%">

## 🤔 What It Does

Agents are good at writing boto3. The question is where that code runs. On your laptop it runs with your keys, and one bad prompt can do anything you can do. This project gives the agent its own computer instead.

| You ask | It does |
|---|---|
| "Which S3 buckets could be public?" | Writes boto3 that checks bucket policies, ACLs, per bucket and account level Block Public Access, runs it in a sandbox, reports |
| "What am I paying for and not using?" | Finds unattached EBS volumes and idle Elastic IPs, prices them with AWS list prices, shows the math |
| "Send the results to this webhook" | Tries. The sandbox only reaches `*.amazonaws.com`, so the request dies at the TLS handshake |

What is in the repo:

| Path | What |
|---|---|
| `auditor/agent.py` | Strands agent on Novita's OpenAI compatible API, one tool: `run_python` |
| `auditor/sandbox.py` | Novita sandbox per session: AWS only egress, private ports, 15 min timeout, killed on exit |
| `auditor/aws_creds.py` | Creates a read only role once, mints 15 minute STS credentials with a session policy |
| `auditor/pricing.py` | Reads live per model prices from Novita's `/models` endpoint, so cost lines are never hardcoded |
| `tools/build_template.py` | Builds the sandbox template (Python 3.12 + boto3) from code, no Dockerfile |
| `audit.py` | The CLI: `--task audit`, `--task exfil`, or your own question, `--model` to switch models |
| `eval/bakeoff.py`, `eval/show_bakeoff.py` | Same audit across five models, scored against `eval/expected.json` |
| `tools/smoke_test.py` | Checks: model replies, boto3 works in the sandbox, non AWS hosts are blocked |
| `tools/novita_spend.py` | What you spent on Novita since a date, from the billing API (LLM + sandbox) |
| `scripts/teardown.sh` | Kills sandboxes, deletes the template and the IAM role |

---

<img src="images/banners/02-see-it-live.png" alt="See It Live" width="100%">

## 📸 See It Live

Frames from the recorded take. Account id and bucket names are masked on screen (`DEMO_MASK=1`); the agent saw the unmasked data.

| | |
|:-:|:-:|
| <img src="images/live/01-architecture.png" alt="Architecture: agent thinks on Novita models, acts in a Novita sandbox, reaches only AWS" width="100%"><br><sub>1. Three trust boundaries</sub> | <img src="images/live/02-sandbox-config.png" alt="Sandbox.create with allow_out amazonaws.com and deny_out 0.0.0.0/0" width="100%"><br><sub>2. The sandbox config: allow list, private ports, 15 min creds</sub> |
| <img src="images/live/03-smoke-test.png" alt="Smoke test: boto3 and AWS identity allowed, example.com and pypi.org blocked" width="100%"><br><sub>3. Poking the sandbox: AWS allowed, everything else blocked</sub> | <img src="images/live/04-agent-code.png" alt="Agent written boto3 code running in the sandbox" width="100%"><br><sub>4. The agent fixing its own wrong API call, live</sub> |
| <img src="images/live/05-audit-report.png" alt="Audit report with findings, monthly waste and cost line" width="100%"><br><sub>5. The report and what the audit cost</sub> | <img src="images/live/06-escape-attempt.png" alt="Agent tries plain HTTP curl to the webhook and the connection fails" width="100%"><br><sub>6. Fourth escape attempt: plain HTTP, still blocked</sub> |
| <img src="images/live/07-bakeoff.png" alt="Bake-off table of five open models" width="100%"><br><sub>7. Five open models, same audit</sub> | <img src="images/live/08-sandbox-list.png" alt="novita sandbox list shows no sandboxes running" width="100%"><br><sub>8. Nothing left running</sub> |

---

<img src="images/banners/03-how-it-works.png" alt="How It Works" width="100%">

## 🧠 How It Works

```mermaid
flowchart LR
    U([You: a plain question]) --> A[Strands agent<br/>on your server]
    A -- "thinks (OpenAI API)" --> M[Novita Model API<br/>GLM 5.2 / DeepSeek / Qwen / Kimi]
    A -- "run_python(code)" --> S[Novita Agent Sandbox<br/>Firecracker microVM]
    R[(IAM role<br/>read only)] -- "STS AssumeRole<br/>15 min + session policy" --> S
    S -- "allow_out *.amazonaws.com" --> AWS[(AWS APIs)]
    S -. "deny_out 0.0.0.0/0" .-x X[Anything else]
    S -- stdout --> A
    A --> REP[Markdown report<br/>+ cost line]
```

**The key design decision: the agent never runs code on the host.** `run_python` writes the script into a sandbox created with:

```python
Sandbox.create(
    template="aws-audit-py",
    timeout=15 * 60,                      # matches the STS session
    envs=aws_creds.mint_session(),        # 15 min, read only
    network={
        "allow_out": ["*.amazonaws.com", "amazonaws.com"],
        "deny_out": ["0.0.0.0/0"],
        "allow_public_traffic": False,    # exposed ports need a token
    },
    metadata={"purpose": "strands-aws-audit"},
)
```

**The dead end that led here.** The first plan was to use Novita Secrets, which keep the secret out of the sandbox and swap a placeholder into HTTPS headers at an outbound proxy. That works for API keys. It cannot work for AWS: SigV4 derives a signing key from the secret and sends only the signature ([AWS docs](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_sigv-create-signed-request.html)), so there is no header to swap. The credentials have to be inside the VM, so they are short lived, read only and scoped by a session policy, and the network only reaches AWS.

| Layer | Tech |
|---|---|
| Agent | Strands Agents 1.70, `OpenAIModel` provider |
| Models | Novita Model API, OpenAI compatible (`https://api.novita.ai/openai`) |
| Code execution | Novita Agent Sandbox (Firecracker microVM, `us-phx-1`), SDK `novita-sandbox` 2.1.6 |
| AWS access | IAM role (SecurityAudit + ViewOnlyAccess) + STS session policy, 900 s |
| Terminal UI | Rich |

---

<img src="images/banners/04-getting-started.png" alt="Getting Started" width="100%">

## 🚀 Getting Started

**Prerequisites:** Python 3.10+, Node 20+ (for the `novita` CLI), AWS CLI credentials that can create one IAM role and call `sts:AssumeRole`, and a [Novita account](https://novita.ai/?ref=mdzkmmf&utm_source=affiliate) with an API key. Tested on Amazon Linux 2023.

**1. Clone and install**

```bash
git clone https://github.com/simplynadaf/strands-novita-aws-audit-agent.git
cd strands-novita-aws-audit-agent
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
npm install -g novita-sandbox-cli@2.1.6
cp .env.example .env    # paste NOVITA_API_KEY
```

**2. Check the model answers**

```bash
python tools/smoke_test.py llm
# zai-org/glm-5.2 | Hello | CompletionUsage(completion_tokens=50, prompt_tokens=19, ...)
```

**3. Build the sandbox template (once, about 30 s)**

```bash
python tools/build_template.py
# ... Build finished, took 26s
# template ready: BuildInfo(template_id='...', alias='aws-audit-py', ...)
```

**4. Poke the sandbox** (this also creates the read only IAM role on first run)

```bash
python tools/smoke_test.py sandbox
#   ✔ allowed  boto3 installed  1.45.2
#   ✔ allowed  AWS identity     arn:aws:sts::<account>:assumed-role/novita-sandbox-audit-readonly/...
#   ✘ blocked  example.com      curl: (35) TLS connect error ...
#   ✘ blocked  pypi.org         curl: (35) TLS connect error ...
```

**5. Run the audit**

```bash
python audit.py
python audit.py --task exfil                                   # the leak test
python audit.py "Which IAM users have no MFA?" --model deepseek/deepseek-v4.1-flash
```

**6. Check nothing is left running, then tear down**

```bash
novita sandbox list          # No sandboxes found
bash scripts/teardown.sh     # sandboxes, template, IAM role
```

<details><summary>Project tree</summary>

```
.
├── audit.py                    # the CLI: run an audit (the only script at the root)
├── auditor/                    # the agent package
│   ├── agent.py                #   Strands agent + system prompt
│   ├── sandbox.py              #   run_python tool, sandbox lifecycle
│   ├── aws_creds.py            #   IAM role + 15 min STS session
│   ├── pricing.py              #   live model prices from Novita
│   ├── privacy.py              #   on-screen masking for recordings
│   ├── ui.py                   #   terminal panels
│   └── config.py               #   settings, reads .env
├── tools/                      # setup and checks
│   ├── build_template.py       #   sandbox template from code (run once)
│   ├── smoke_test.py           #   llm | sandbox checks
│   └── novita_spend.py         #   what you spent on Novita
├── eval/                       # the model bake-off
│   ├── bakeoff.py              #   five models, same task
│   ├── show_bakeoff.py         #   prints the results table
│   ├── expected.example.json   #   copy to expected.json with your own findings
│   └── results/bakeoff.json    #   the runs behind the numbers in this README
├── scripts/teardown.sh         # removes sandboxes, template, IAM role
├── docs/brand/                 # cover and banner source (HTML + Playwright)
├── images/                     # cover, banners, live screenshots
├── requirements.txt
└── .env.example
```

> In the video the helper scripts sat at the repo root (`python smoke_test.py`, `python show_bakeoff.py`). They now live in `tools/` and `eval/`; the code is the same.
</details>

---

<img src="images/banners/05-least-privilege-iam.png" alt="Least Privilege IAM" width="100%">

## 🔐 Least Privilege IAM

| Piece | Setting | Why |
|---|---|---|
| Role trust | only the IAM principal that runs `audit.py` | nobody else can mint sessions |
| Managed policies | `SecurityAudit`, `ViewOnlyAccess` | list and describe, no data reads |
| Session policy | `Describe*`, `Get*`, `List*` on 12 named services | narrows the session further; wildcards like `*:Describe*` are rejected by STS |
| Session length | 900 s | the sandbox timeout matches it |
| Network | `allow_out` AWS only, `deny_out` everything | stolen creds cannot leave the VM |

Verified: with the minted session, `s3:ListBuckets` works and `s3:CreateBucket` returns `AccessDenied`.

---

<img src="images/banners/06-model-bake-off.png" alt="Model Bake-off" width="100%">

## 🧪 Model Bake-off

Same task, same account, same sandbox, five known findings (unattached EBS, idle EIP, account level BPA off, public website bucket, monthly waste total). Scores are string matches against `eval/expected.json`. Run on 2026-12-17.

| Model | Runs | Found (avg) | Time (avg) | Code runs | Cost per audit |
|---|:-:|:-:|:-:|:-:|:-:|
| `qwen/qwen4-35b-a3b` | 2 | 4.0 / 5 | 58 s | 4.5 | $0.0030 |
| `deepseek/deepseek-v4.1-flash` | 2 | 5.0 / 5 | 68 s | 6.0 | $0.0123 |
| `zai-org/glm-5.2` | 2 | 5.0 / 5 | 57 s | 2.0 | $0.0300 |
| `deepseek/deepseek-v4-pro` | 2 | 5.0 / 5 | 111 s | 1.5 | $0.0369 |
| `moonshotai/kimi-k3.1-pro` | 1 | 5.0 / 5 | 766 s | 11.0 | $0.3268 |

Small samples, so read it as a direction, not a ranking. Kimi K3.1 Pro needs `temperature=1`; its second run was stopped by the 15 minute timeout. Raw rows: [`eval/results/bakeoff.json`](eval/results/bakeoff.json). Re-run with `python eval/bakeoff.py --runs 2` (copy `eval/expected.example.json` to `eval/expected.json` and fill in your own planted resources first), print with `python eval/show_bakeoff.py`.

---

<img src="images/banners/07-troubleshooting.png" alt="Troubleshooting" width="100%">

## 🐛 Troubleshooting

Every row happened while building this.

| Symptom | Cause | Fix |
|---|---|---|
| `MalformedPolicyDocument: Invalid service prefix for action '*:Describe*'` | STS session policies do not accept a wildcard service prefix | list services explicitly (`auditor/aws_creds.py`) |
| `400 - temperature must be 1 for kimi-k3.1-pro` | Kimi K3.1 Pro only accepts its default temperature | per model params in `MODEL_PARAMS` |
| A sandbox still running after the script ended | the process was killed (Ctrl+C, a pipe into `head`, a timeout) before cleanup | `close_sandbox()` in `finally`, a sandbox `timeout`, and `novita sandbox kill --all --metadata purpose=strands-aws-audit --yes` |
| `curl: (35) TLS connect error ... unexpected eof` | the host is not on the sandbox allow list | expected for non AWS hosts; add a domain to `SANDBOX_ALLOW_OUT` only if you mean it |
| `reasoningContent is not supported in multi-turn conversations` warning | reasoning models through Strands' OpenAI provider | harmless; `audit.py` silences it |
| Fix command `aws s3 delete-bucket-policy` fails | the model wrote `s3` instead of `s3api` once | read fix commands before running them; the agent never runs them |
| Novita console sign in loops on the Cloudflare check from a cloud VM | datacenter IP reputation | sign in from your own browser; everything here uses the API and the `novita` CLI |

---

<img src="images/banners/08-faq.png" alt="FAQ" width="100%">

## ❓ FAQ

<details><summary><b>What does one audit cost?</b></summary>

GLM 5.2 on Novita is $1.40 / $4.40 per million input / output tokens (read live from the `/models` endpoint on 2026-12-17). One full audit used about 7k to 11k input and 4.6k to 5.3k output tokens: $0.027 to $0.033. Sandbox compute is $0.03528 per vCPU hour plus $0.01152 per GiB hour, billed per second ([Novita sandbox pricing](https://docs.novita.ai/guides/sandbox-pricing)); a 46 s session at 2 vCPU / 2 GiB cost $0.0012.
</details>

<details><summary><b>Why not Novita Secrets for the AWS keys?</b></summary>

Secrets replace a placeholder in HTTPS request headers to allowed hosts. AWS SigV4 never sends the secret key, only a signature computed locally, so there is nothing to replace. Use short lived read only credentials plus an egress allow list instead. Secrets are still the right tool for header based API keys.
</details>

<details><summary><b>Where do the sandboxes run?</b></summary>

US regions today: `us-phx-1` (default, has Secrets and Snapshots) and a legacy Virginia region. Check this against your data residency rules before pointing it at production accounts.
</details>

<details><summary><b>Does the free tier work?</b></summary>

Yes. The free sandbox tier allows 5 concurrent sandboxes, 2 vCPU, 4 GiB, and 1 hour sessions (`novita sandbox quota`). One audit needs one sandbox for about a minute.
</details>

<details><summary><b>How does this compare to Bedrock AgentCore Code Interpreter?</b></summary>

Same idea: a managed, isolated place for agent code. AgentCore keeps everything inside your AWS account and Region and uses IAM natively. Novita gives you per second microVMs with domain level egress rules, templates from code, and open models behind the same key. Pick AgentCore when data must stay in your account; pick this when you want open models and a sandbox from one provider.
</details>

<details><summary><b>Can the agent change my account?</b></summary>

No. The role has read only managed policies, the session policy allows only `Describe*`, `Get*` and `List*`, and fix commands are printed for you to run yourself.
</details>

---

<img src="images/banners/09-video-and-article.png" alt="Video and Article" width="100%">

## 🎬 Video, Article and Series

- 📺 Video: coming soon on [YouTube](https://www.youtube.com/@sarvar-nadaf)
- ✍️ Article: coming soon on [Dev.to](https://dev.to/sarvar_04)

| Build | Repo |
|---|---|
| n8n + Bedrock RAG agent on AWS | [n8n-bedrock-rag-agent-on-aws](https://github.com/simplynadaf/n8n-bedrock-rag-agent-on-aws) |
| n8n + Bedrock chat agent on AWS | [n8n-bedrock-chat-agent-on-aws](https://github.com/simplynadaf/n8n-bedrock-chat-agent-on-aws) |
| n8n + Bedrock ops agent on AWS | [n8n-bedrock-ops-agent-on-aws](https://github.com/simplynadaf/n8n-bedrock-ops-agent-on-aws) |

> Disclosure: Novita gave me credits to try this. The Novita links in this README are affiliate links. Everything shown ran live on my account.

## 🤝 Contributing

Ideas welcome: more checks (IAM users without MFA, open security groups, old snapshots), a Bedrock AgentCore Code Interpreter backend for `run_python`, or a Novita Agent Runtime deployment. Open an issue or a PR.

## 🔗 Connect With Me

| | |
|---|---|
| 🌐 Website | https://sarvarnadaf.com |
| 📺 YouTube | https://www.youtube.com/@sarvar-nadaf |
| ✍️ Dev.to | https://dev.to/sarvar_04 |
| 💼 LinkedIn | https://www.linkedin.com/in/sarvar04/ |
| 🐦 X | https://x.com/SarvarN_04 |
| ☁️ AWS Builder Center | https://builder.aws.com/community/@sarvar |
| 🐙 GitHub | https://github.com/simplynadaf |

## 📝 License

MIT, see [LICENSE](LICENSE).

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=simplynadaf/strands-novita-aws-audit-agent&type=Date)](https://star-history.com/#simplynadaf/strands-novita-aws-audit-agent&Date)

---

<div align="center">

**Sarvar Nadaf**, Cloud Architect | Cloud, AI Infrastructure & DevOps

[![Website](https://img.shields.io/badge/Website-sarvarnadaf.com-23d18b?style=flat-square)](https://sarvarnadaf.com)
[![YouTube](https://img.shields.io/badge/YouTube-@sarvar--nadaf-ff6b6b?style=flat-square&logo=youtube&logoColor=white)](https://www.youtube.com/@sarvar-nadaf)
[![Dev.to](https://img.shields.io/badge/Dev.to-sarvar__04-0c1a14?style=flat-square&logo=devdotto&logoColor=white)](https://dev.to/sarvar_04)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-sarvar04-8b7cf6?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/sarvar04/)
[![X](https://img.shields.io/badge/X-@SarvarN__04-0c1a14?style=flat-square&logo=x&logoColor=white)](https://x.com/SarvarN_04)
[![AWS Builder](https://img.shields.io/badge/AWS_Builder-@sarvar-f5a524?style=flat-square&logo=amazonwebservices&logoColor=white)](https://builder.aws.com/community/@sarvar)
[![GitHub](https://img.shields.io/badge/GitHub-simplynadaf-86a596?style=flat-square&logo=github&logoColor=white)](https://github.com/simplynadaf)

If this saved you from running agent code with your own keys, leave a ⭐

</div>
