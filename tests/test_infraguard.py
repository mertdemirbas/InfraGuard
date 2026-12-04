import unittest
from unittest.mock import patch
import subprocess
import infraguard as ig


class HealthTests(unittest.TestCase):
    def test_thresholds(self):
        for percent, expected in [(79.9, 'OK'), (80, 'WARNING'), (90, 'CRITICAL')]:
            self.assertEqual(ig.usage('disk', percent, 80, 90)['status'], expected)

    def test_exit_priority(self):
        for statuses, expected in [(['OK'], 0), (['WARNING'], 1), (['UNKNOWN', 'WARNING'], 3), (['UNKNOWN', 'CRITICAL'], 2)]:
            self.assertEqual(ig.exit_code([{'status': s} for s in statuses]), expected)

    @patch('infraguard.shutil.which', return_value=None)
    def test_missing_command(self, _):
        self.assertEqual(ig.service('nginx')['status'], 'UNKNOWN')

    @patch('infraguard.shutil.which', return_value='/usr/bin/systemctl')
    @patch('infraguard.subprocess.run')
    def test_service_status(self, run, _):
        for code, out, expected in [(0, 'active', 'OK'), (3, 'inactive', 'CRITICAL'), (1, '', 'UNKNOWN')]:
            run.return_value = subprocess.CompletedProcess([], code, out, '')
            self.assertEqual(ig.service('nginx')['status'], expected)

    @patch('infraguard.shutil.which', return_value='/usr/bin/crm_mon')
    @patch('infraguard.subprocess.run')
    def test_cluster_not_false_ok(self, run, _):
        run.return_value = subprocess.CompletedProcess([], 0, 'output', '')
        self.assertEqual(ig.cluster()['status'], 'UNKNOWN')

    def test_guarded_error(self):
        def fail():
            raise OSError('unavailable')
        self.assertEqual(ig.guarded('disk', fail)['status'], 'UNKNOWN')


if __name__ == '__main__':
    unittest.main()
