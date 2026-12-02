import pytest

from backend.opcua.opcua_client import OPCUAClient, OPCUAControlExecutor


@pytest.mark.asyncio
async def test_physical_write_is_disabled_by_default(monkeypatch):
    monkeypatch.delenv("OPCUA_PHYSICAL_WRITE_ENABLED", raising=False)
    client = OPCUAClient.__new__(OPCUAClient)
    client.control_nodes = {"load_factor": "ns=2;s=LoadFactor"}
    called = False

    async def fake_write_node(*args, **kwargs):
        nonlocal called
        called = True
        return True

    client.write_node = fake_write_node
    assert await client.write_control_setpoint("load_factor", 0.5) is False
    assert called is False


@pytest.mark.asyncio
async def test_status_node_is_never_writable(monkeypatch):
    monkeypatch.setenv("OPCUA_PHYSICAL_WRITE_ENABLED", "true")
    client = OPCUAClient.__new__(OPCUAClient)
    client.control_nodes = {"system_status": "ns=2;s=SystemStatus"}
    assert await client.write_control_setpoint("system_status", 1.0) is False


@pytest.mark.asyncio
async def test_load_factor_requires_finite_value_and_enforces_bounds(monkeypatch):
    monkeypatch.setenv("OPCUA_PHYSICAL_WRITE_ENABLED", "true")
    client = OPCUAClient.__new__(OPCUAClient)
    client.control_nodes = {"load_factor": "ns=2;s=LoadFactor"}
    calls = []

    async def fake_write_node(node_id, value, data_type):
        calls.append((node_id, value))
        return True

    client.write_node = fake_write_node
    assert await client.write_control_setpoint("load_factor", float("nan")) is False
    assert await client.write_control_setpoint("load_factor", 1.2) is False
    assert calls == []
    assert await client.write_control_setpoint("load_factor", 0.5) is True
    assert calls == [("ns=2;s=LoadFactor", 0.5)]


class FakeOPCUAClient:
    def __init__(self):
        self.calls = 0

    async def write_control_setpoint(self, parameter, value):
        self.calls += 1
        return True


@pytest.mark.asyncio
async def test_action_cannot_be_reapproved_or_executed_twice():
    client = FakeOPCUAClient()
    executor = OPCUAControlExecutor(client)
    await executor.propose_control_action(
        action_id="once-only",
        parameter="load_factor",
        current_value=0.5,
        proposed_value=0.6,
        reason="test",
    )

    assert await executor.approve_control_action("once-only", "engineer") is True
    result = await executor.execute_control_action("once-only")
    assert result["success"] is True
    assert await executor.approve_control_action("once-only", "engineer") is False
    second_result = await executor.execute_control_action("once-only")
    assert second_result["success"] is False
    assert client.calls == 1


@pytest.mark.asyncio
async def test_proposal_rejects_non_finite_values():
    executor = OPCUAControlExecutor(FakeOPCUAClient())
    with pytest.raises(ValueError):
        await executor.propose_control_action(
            action_id="invalid",
            parameter="load_factor",
            current_value=0.5,
            proposed_value=float("inf"),
            reason="invalid numeric proposal",
        )
