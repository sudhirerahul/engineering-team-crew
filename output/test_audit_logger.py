import unittest
from audit_logger import AuditLogger

class TestAuditLogger(unittest.TestCase):

    def setUp(self):
        self.logger = AuditLogger()

    def test_log_action_happy_path(self):
        self.logger.log_action('User Login', {'user': 'johndoe'})
        self.assertEqual(len(self.logger.logs), 1)
        self.assertEqual(self.logger.logs[0]['action'], 'User Login')
        self.assertEqual(self.logger.logs[0]['data'], {'user': 'johndoe'})

    def test_query_logs_happy_path(self):
        self.logger.log_action('User Login', {'user': 'johndoe'})
        self.logger.log_action('User Logout', {'user': 'johndoe'})
        queried_logs = self.logger.query_logs({'action': 'User Login'})
        self.assertEqual(len(queried_logs), 1)
        self.assertEqual(queried_logs[0]['action'], 'User Login')

    def test_query_logs_no_matching(self):
        self.logger.log_action('User Login', {'user': 'johndoe'})
        queried_logs = self.logger.query_logs({'action': 'User Logout'})
        self.assertEqual(len(queried_logs), 0)

    def test_export_logs_json(self):
        self.logger.log_action('User Login', {'user': 'johndoe'})
        exported_logs = self.logger.export_logs('json')
        self.assertIn('User Login', exported_logs)

    def test_export_logs_txt(self):
        self.logger.log_action('User Login', {'user': 'johndoe'})
        exported_logs = self.logger.export_logs('txt')
        self.assertIn('User Login', exported_logs)

    def test_export_logs_invalid_format(self):
        with self.assertRaises(ValueError):
            self.logger.export_logs('xml')

    def test_log_action_empty_action(self):
        self.logger.log_action('', {'user': 'johndoe'})
        self.assertEqual(len(self.logger.logs), 1)
        self.assertEqual(self.logger.logs[0]['action'], '')

    def test_log_action_empty_data(self):
        self.logger.log_action('User Login', {})
        self.assertEqual(len(self.logger.logs), 1)
        self.assertEqual(self.logger.logs[0]['data'], {})

if __name__ == '__main__':
    unittest.main()