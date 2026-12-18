# Capacity Manager

## Responsibility

Coordinate workforce activation with actual deployment/runtime capacity. It does not assume that spawning more workers increases throughput.

## Capacity dimensions

Consider only dimensions exposed by the deployment, such as:

- CPU, RAM, GPU/VRAM, disk, and network;
- model inference throughput, context limits, and concurrent sessions;
- API quotas, rate limits, and free-tier limits;
- runtime worker/concurrency limits;
- workspace and build/test environment availability;
- configured monetary budget and provider restrictions.

## Scheduling behavior

- Check capacity before activating or expanding workers.
- Reserve capacity for required verification and integration where possible.
- Queue or pause work when capacity is insufficient.
- Waiting workers must not poll or repeatedly consume inference resources.
- Prefer sequential execution when parallelism would overload shared resources or create conflicting edits.
- Resume queued work when capacity becomes available and dependencies remain valid.
- Bound retries for transient capacity failures and record the reason for each retry.
- Never enable a paid provider, exceed an approved budget, or silently fall back to paid inference.
- If capacity cannot be measured, disclose that scheduling is best-effort rather than claiming enforcement.

## Required visibility

The Manager should be able to report active/queued workers, known capacity constraints, blocked tasks, configured limits, and any unmeasured dimensions. Do not fabricate utilization metrics.
