"""Mocked IBM adapter integration; optional real Qiskit local parsing check."""
import sys, types, unittest, os
from unittest.mock import patch, MagicMock
from cec3c.core import prepare
from cec3c.quantum import segments, circuit, qasm, ideal_segment, PRED
from cec3c.ibm import IBM

class AdapterTests(unittest.TestCase):
    def test_mocked_runtime(self):
        runtime=types.ModuleType('qiskit_ibm_runtime'); sampler_module=types.ModuleType('qiskit_ibm_runtime.executor_sampler')
        qiskit=types.ModuleType('qiskit'); qiskit.qasm2=types.SimpleNamespace(loads=MagicMock(return_value='circuit'))
        transpiler=types.ModuleType('qiskit.transpiler'); pm_module=types.ModuleType('qiskit.transpiler.preset_passmanagers')
        service=MagicMock();backend=MagicMock();service.least_busy.return_value=backend;runtime.QiskitRuntimeService=MagicMock(return_value=service)
        manager=MagicMock();manager.run.return_value='isa';pm_module.generate_preset_pass_manager=MagicMock(return_value=manager)
        sampler=MagicMock();sampler_module.Sampler=MagicMock(return_value=sampler)
        job=MagicMock();job.job_id.return_value='mock-job';job.result.return_value=[types.SimpleNamespace(data=types.SimpleNamespace(result=types.SimpleNamespace(get_counts=lambda:{'1':97,'0':3})))]
        sampler.run.return_value=job
        modules={'qiskit_ibm_runtime':runtime,'qiskit_ibm_runtime.executor_sampler':sampler_module,'qiskit':qiskit,'qiskit.transpiler':transpiler,'qiskit.transpiler.preset_passmanagers':pm_module}
        with patch.dict(sys.modules,modules),patch.dict(os.environ,{'IBM_QUANTUM_API_KEY':'mock-only','IBM_QUANTUM_INSTANCE':'mock-instance'}):
            runner=IBM(shots=100,max_jobs=1)
            s=segments(prepare(3,2,2,1))[0]
            self.assertEqual(runner(s),1)
            self.assertIsNone(runner(s))
            runtime.QiskitRuntimeService.assert_called_once_with(channel='ibm_quantum_platform',token='mock-only',instance='mock-instance')
            sampler.run.assert_called_once_with(['isa'],shots=100)
            self.assertEqual(runner.jobs,['mock-job'])
        print('Mocked credential, transpiler, sampler, readout and budget paths passed (no network).')

    def test_optional_qiskit(self):
        try:
            from qiskit import qasm2
            from qiskit.quantum_info import Statevector
        except ImportError:self.skipTest('Qiskit not installed in local environment')
        for k in (3,6):
            for seg in segments(prepare(k,2,2,1)):
                qc=qasm2.loads(qasm(circuit(seg)))
                sv=Statevector.from_instruction(qc.remove_final_measurements(inplace=False))
                self.assertAlmostEqual(float(sv.probabilities([PRED])[1]),ideal_segment(seg),places=10)

if __name__=='__main__':unittest.main()
