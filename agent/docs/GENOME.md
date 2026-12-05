# Countermeasure Genome

The Countermeasure Genome is a library of parameterized, composable defensive primitives.

## Action space

```yaml
actions:
  spectral:
    - notch_filter(f_center, bandwidth)
    - frequency_hop(pattern_id, dwell_time)
    - adaptive_power(delta_db)
    - beam_null(angle)
    - bandwidth_reduction(factor)
  protocol:
    - rate_adaptation(mcs_index)
    - retransmission_policy(mode)
    - protocol_fallback(profile_id)
  cognitive:
    - request_more_observation(duration)
    - escalate_to_human(reason_code)
    - trigger_reflect_tier(hypothesis_id)
```

The policy may compose primitives instead of choosing from a fixed, single-action menu. Every composition must remain defensive and pass the Constitutional Spectrum Policy safety shield before actuation.
