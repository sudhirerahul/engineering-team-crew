import unittest
from prd_generator import PRDGenerator

class MockRoadmapGenerator:
    pass

class TestPRDGenerator(unittest.TestCase):
    def setUp(self):
        self.roadmap_generator = MockRoadmapGenerator()
        self.prd_generator = PRDGenerator(self.roadmap_generator)

    def test_generate_prdroadmap_item_happy_path(self):
        roadmap_item = {'feature': 'User Login', 'description': 'Allow users to log in.', 'priority': 'High'}
        expected_output = 'Feature: User Login\nDescription: Allow users to log in.\nPriority: High'
        self.assertEqual(self.prd_generator.generate_prdroadmap_item(roadmap_item, 'text'), expected_output)

    def test_generate_prdroadmap_item_markdown(self):
        roadmap_item = {'feature': 'User Registration', 'description': 'Users can register an account.', 'priority': 'Medium'}
        expected_output = '# User Registration\n\nFeature: User Registration\nDescription: Users can register an account.\nPriority: Medium'
        self.assertEqual(self.prd_generator.generate_prdroadmap_item(roadmap_item, 'markdown'), expected_output)

    def test_generate_prdroadmap_item_pdf(self):
        roadmap_item = {'feature': 'Password Reset', 'description': 'Users can reset their password.', 'priority': 'Low'}
        expected_output = 'PDF format: Feature: Password Reset\nDescription: Users can reset their password.\nPriority: Low'
        self.assertEqual(self.prd_generator.generate_prdroadmap_item(roadmap_item, 'pdf'), expected_output)

    def test_generate_prdroadmap_item_invalid_format(self):
        roadmap_item = {'feature': 'Profile Update', 'description': 'Users can update their profile.', 'priority': 'Low'}
        expected_output = ''
        self.assertEqual(self.prd_generator.generate_prdroadmap_item(roadmap_item, 'invalid_format'), expected_output)

    def test_handle_missing_fieldsroadmap_item(self):
        roadmap_item = {'feature': 'Feature without description'}
        expected_output = {'feature': 'Feature without description', 'description': 'Missing', 'priority': 'Missing'}
        self.assertEqual(self.prd_generator.handle_missing_fieldsroadmap_item(roadmap_item), expected_output)

    def test_handle_all_fields(self):
        roadmap_item = {'feature': 'Complete Feature', 'description': 'This has all fields', 'priority': 'High'}
        expected_output = {'feature': 'Complete Feature', 'description': 'This has all fields', 'priority': 'High'}
        self.assertEqual(self.prd_generator.handle_missing_fieldsroadmap_item(roadmap_item), expected_output)

if __name__ == '__main__':
    unittest.main()