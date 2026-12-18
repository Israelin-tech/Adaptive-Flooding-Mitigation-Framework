from dataclasses import dataclass, field

@dataclass
class SALNode:
    node_id: str
    mode: str = "high_performance"
    healthy: bool = True
    collected_count: int = 0
    records: list = field(default_factory=list)

    def select_mode(self, packets_per_sec, workload):
        self.mode = "high_performance" if packets_per_sec > 700 or workload > 0.70 else "energy_saving"
        return self.mode

    def collect(self, observation):
        self.collected_count += 1
        self.select_mode(
            float(observation.get("packets_per_sec", 0)),
            float(observation.get("request_rate", 0)) / 6000.0
        )
        record = dict(observation)
        record.update({"sal_node": self.node_id, "sal_mode": self.mode, "sal_healthy": self.healthy})
        self.records.append(record)
        return record

    def diagnose_and_heal(self, diagnosis="NetworkAttack"):
        was_healthy = self.healthy
        self.healthy = False
        action = "isolate_node_and_reroute" if diagnosis == "NetworkAttack" else "simulate_hardware_restart"
        self.healthy = True
        return {
            "node_id": self.node_id, "diagnosis": diagnosis, "was_healthy": was_healthy,
            "recovery_action": action, "healthy_after_recovery": self.healthy,
            "simulated_only": True
        }
