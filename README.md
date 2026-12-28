# Where did sample 2 go?

A small ROS 2 Jazzy exercise inspired by a reliable UDP assignment at KTH.
If a receiver sees IDs 1 and 3, can it tell whether sample 2 ever left the sensor?

The Python publisher generates 100 sample slots at 10 Hz after discovering a subscriber.
Depth follows a sine wave, pressure is a rough function of depth, and temperature has
seeded noise. These are synthetic inputs, with no vehicle dynamics or physical sensors.

## Start with plain UDP

    python3 -B loopback.py
    python3 -B -m unittest discover -s test

The first command sends sequence numbers to a local UDP socket. With seed 42 and
a skip probability of 0.1, the sender skips 13 of 100 slots. Compare your run with
loopback-example.txt. This control only checks the accounting idea.

## Run ROS on a Mac with Docker Desktop

From this directory with Docker running:

    docker build -t marine-qw:review .
    ./run.sh reliable
    ./run.sh best_effort
    SKIP=0 ./run.sh reliable

Each invocation uses an isolated container and a new results directory. The launch
file sets both endpoints to the same QoS on /marine/telemetry (JSON in std_msgs/String).
After 14 seconds the script stops the launch and runs compare.py. If startup takes
too long, increase the timeout in run.sh. A partial source log fails the check.

- source.csv records skipped slots and successful returns from publish().
- telemetry.csv records subscriber callbacks. latency_ms measures sample age. The current launch file adds no artificial delay. Both nodes use the same host monotonic clock.
- not_observed lists published IDs without a callback by shutdown. A missing callback
  alone does not establish a network drop.

A comparison worth making: look up ID 2 in each source log, then look for it in
each receiver log. Would a different DDS reliability policy change what happens
before publish()? This experiment does not impair the DDS transport. It cannot
establish which policy handles network loss better.

The code was revised with AI assistance. No Gazebo, robot control or field data.

## Local runs, 28 December 2026

The original launch setting added 20 ms before publishing. Raw logs under results/baseline were generated in Docker with seed 42. Each run
used 100 slots. The original timed shutdown produced interrupt warnings after
collection. The runner now signals only the launch process.

| Policy | Skip probability | Skipped | Published | Unique received | Mean sample age (ms) |
|---|---:|---:|---:|---:|---:|
| Reliable | 0 | 0 | 100 | 100 | 25.02 |
| Reliable | 0.1 | 13 | 87 | 87 | 24.29 |
| Best effort | 0.1 | 13 | 87 | 87 | 24.73 |

With the same seed, both 0.1 runs omitted ID 2 at the source. Neither had
missing published IDs. These short concurrent runs do not rank the policies by speed.
A repeat Reliable run under results/recheck exited cleanly and received 87/87.

## Follow-up with a higher skip probability

The two logs in results/follow-up each contain 100 slots, 36 skipped and 64
received. The measured mean ages were 24.62 ms (Reliable) and 31.03 ms
(Best Effort). These CSVs do not record the image build or delay setting.
Rebuild after editing the launch file before testing the zero-delay configuration.
