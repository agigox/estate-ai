# EstateAI V1 release

## Local acceptance

On 30 November 2026 the production build ran on port 3003 against FastAPI and Ollama. Chrome exercised the desktop and mobile navigation, the simulator, the document assistant and the retry flow. Three reference cases use the real services.

| Browser action | Expected result |
|---|---|
| Simulate a Versailles apartment, 72 m² of DVF built area, 3 main rooms, ordinary single-dwelling sale | The two scenarios return €526,274.55 without a recorded dependency and €498,349.90 with one. The UI rounds each to whole euros. |
| Select the Versailles apartment and ask how many bedrooms it has | Two bedrooms, supported by `01-versailles-appartement.pdf`, page 1. |
| Select the Sartrouville house and ask its construction year | The UI displays “Information non trouvée”. |

From `web/` on a machine with Chrome and the web dependencies installed, run `npm run test:v1` against the local production build. For the deployed version set `ESTATEAI_BASE_URL` to its public HTTPS origin, then run the same command. Six checks use the browser and real services, including the three cases above, an unsupported surface, navigation and the mobile menu.

## Hosting decision

Estimate for a small portfolio demo in Paris (`eu-west-3`), in USD before tax. Both options keep the website available when the developer’s Mac is off.

| Option | Monthly estimate | Work before release |
|---|---:|---|
| EC2 Linux ARM `t4g.medium` + Amazon Bedrock Nova Lite | **$33.09** at 730 hours and 1,000 questions | Connect the generation call to Bedrock, verify the model artifact on ARM and rerun all 20 RAG cases. The EU inference profile can process requests in another EU region. |
| Lightsail Linux, 16 GB / 4 vCPUs, public IPv4, with Ollama on the same host | **$84** for the instance for a full month | Verify the `qwen2.5:7b` model ID and measure cold and warm response times on the instance CPU against the existing 120-second generation timeout. |

The EC2 example includes compute at $0.0376/hour, baseline gp3 storage at $0.0928/GiB-month for 20 GiB, and one IPv4 address at $0.005/hour. The Bedrock allowance in this example is $0.14 for 1,000 requests with 1,000 input tokens and 150 output tokens each. Domain registration, backups, extra transfer, monitoring charges and surplus CPU credits can increase the bill. [Paris EC2 and EBS rates](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/eu-west-3/index.csv) · [IPv4 pricing](https://aws.amazon.com/vpc/pricing/) · [Paris Bedrock rates](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrock/current/eu-west-3/index.json) · [Nova Lite regions](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-lite.html) · [Lightsail pricing](https://aws.amazon.com/lightsail/pricing/)

## Release steps

1. Confirm the hosting option, budget, account access, service quotas and HTTPS hostname. Set a billing alert and choose request and concurrency limits before inviting visitors. A budget alert sends a notification and spending can continue.
2. Install the locked web dependencies on Linux with `npm ci`, build the frontend, and install the pinned Python requirements. Transfer the two trusted files below through an authenticated channel to `models/dvf-demo-v1/`. Verify both hashes before starting FastAPI. The four fictional PDFs ship in Git.
3. Put an HTTPS reverse proxy in front of Next.js. Set `APP_ORIGIN` to the exact public origin and `API_BASE_URL=http://127.0.0.1:8000`. Bind application services to loopback and restrict administration to the operator. Provide restart-on-boot, request limits, a bounded generation queue and status/error monitoring. Keep question text out of logs.
4. For EC2, use an instance role scoped to the EU inference profile and required destination models. Verify invocation rights and quotas. For Lightsail, keep Ollama on loopback and load the verified model. Test one request from a cold start and two simultaneous requests to confirm latency and overload behavior.
5. From outside the host, verify HTTPS, both tools and mobile navigation using the cases above. Repeat after a service restart. Record the actual URL, latency and test results. The API's `/health` checks the estimator artifact only.
6. To end the pilot, remove the demo DNS record, terminate EC2 or delete the Lightsail instance, release any reserved public IPv4 address, remove unneeded disks, snapshots, alarms and logs, and check Billing. A stopped Lightsail instance still incurs charges. [Lightsail billing FAQ](https://aws.amazon.com/lightsail/faq/)

### Trusted artifact checksums

```text
dbec167470e3c10df4a307997c373e819aba89103631fe8793d2001ca57bab9f  metadata.json
7d433491c16c4417835a22e6af7138577563d074a2f3677041435cd4385ac86b  pipeline.joblib
```

The estimator uses scikit-learn 1.7.2. The local RAG acceptance run used Ollama model ID `845dbda0ea48`. Public HTTPS and cloud inference still require verification on the chosen host.
