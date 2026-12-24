"""Tests for how the runner treats requests it cannot draw. Nothing is drawn and ComfyUI is never started.
The runner needs the libraries from requirements.txt; without them these tests are skipped.

    .venv\\Scripts\\python.exe -m unittest
"""
import json, os, tempfile, unittest
from unittest import mock

try:
    from studio import runner
except ImportError:  # Pillow or psutil is not installed
    runner = None


@unittest.skipIf(runner is None, 'the runner needs the libraries from requirements.txt')
class CannotRun(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.queue, self.failed = os.path.join(tmp.name, 'queue'), os.path.join(tmp.name, 'failed')
        os.makedirs(self.queue)
        os.makedirs(self.failed)
        self.status = os.path.join(tmp.name, 'status.json')
        for patch in (mock.patch.multiple(runner, QUEUE=self.queue, FAILED=self.failed, STATUS=self.status,
                                          LOG=os.path.join(tmp.name, 'runner.log')),
                      mock.patch('builtins.print')):
            patch.start()
            self.addCleanup(patch.stop)

    def put(self, name, text):
        path = os.path.join(self.queue, name + '.json')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
        return path

    def error(self, name):
        with open(os.path.join(self.failed, name + '.error.txt'), encoding='utf-8') as f:
            return f.read()

    def test_a_cancelled_request_is_skipped(self):
        runner.run_request(os.path.join(self.queue, 'gone.json'))  # the file is not there any more: no error
        self.assertEqual(os.listdir(self.failed), [])

    def test_a_broken_file_goes_to_failed(self):
        for name, text in (('broken', '{not json'), ('a-list', '[1, 2]')):
            runner.run_request(self.put(name, text))
            self.assertTrue(self.error(name))
            self.assertTrue(os.path.exists(os.path.join(self.failed, name + '.json')))
        self.assertEqual(os.listdir(self.queue), [])

    def test_an_unknown_project_goes_to_failed_and_the_status_names_the_request(self):
        runner.run_request(self.put('lost', json.dumps({'project': 'no-such-project', 'title': 'Lost',
                                                        'items': [{'name': 'a', 'prompt': 'b'}]})))
        self.assertIn('no-such-project', self.error('lost'))
        with open(self.status, encoding='utf-8') as f:
            status = json.load(f)
        self.assertEqual((status['state'], status['request'], status['title']), ('starting', 'lost', 'Lost'))

    def test_a_request_with_problems_goes_to_failed(self):
        runner.run_request(self.put('bad', json.dumps({'project': 'demo', 'mode': 'chain', 'models': ['zimage'],
                                                       'items': 'rocks'})))
        self.assertIn('items', self.error('bad'))

    def test_moving_a_file_that_is_gone_is_not_an_error(self):
        runner.move_quietly(os.path.join(self.queue, 'gone.json'), os.path.join(self.failed, 'gone.json'))


if __name__ == '__main__':
    unittest.main()
