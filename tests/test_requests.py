"""Tests for the request logic (studio/requests.py). They need only Python's standard library:

    .venv\\Scripts\\python.exe -m unittest
"""
import os, tempfile, unittest
from unittest import mock

from studio import config, requests
from studio.requests import jobs, problems, shape

PROJECT = {'root': 'x', 'default_model': 'zimage', 'for_sale': True,
           'styles': {'cartoon': {'prefix': 'cartoon art', 'negative': 'photo'}}}


def req(**kw):
    base = {'project': 'demo', 'title': 'Test', 'mode': 'single', 'models': ['zimage'],
            'items': [{'name': 'rock', 'kind': 'sprite', 'prompt': 'a rock'}]}
    base.update(kw)
    return base


class Jobs(unittest.TestCase):
    def test_single_makes_one_job_per_item_and_count(self):
        out = jobs(req(count=3), PROJECT)
        self.assertEqual([j['key'] for j in out], ['rock__v1', 'rock__v2', 'rock__v3'])
        self.assertEqual(len({j['seed'] for j in out}), 3)

    def test_compare_adds_the_model_to_the_name(self):
        out = jobs(req(mode='compare', models=['zimage', 'klein']), PROJECT)
        self.assertEqual([j['name'] for j in out], ['rock-zimage', 'rock-klein'])

    def test_compare_keeps_a_name_that_already_has_a_field(self):
        r = req(mode='compare', models=['zimage', 'klein'], looks={'zimage': 48, 'klein': 49})
        r['items'][0]['name'] = 'rock-{look}'
        self.assertEqual([j['name'] for j in jobs(r, PROJECT)], ['rock-48', 'rock-49'])

    def test_chain_jobs_are_for_the_second_model(self):
        out = jobs(req(mode='chain', models=['zimage', 'klein'], chain_denoise=0.3), PROJECT)
        self.assertEqual([(j['model'], j['chain']) for j in out], [('klein', {'draft_model': 'zimage', 'denoise': 0.3})])

    def test_style_words_are_added(self):
        j = jobs(req(style='cartoon'), PROJECT)[0]
        self.assertEqual(j['prompt'], 'cartoon art, a rock')
        self.assertEqual(j['negative'], 'photo')

    def test_same_name_gives_the_same_seed(self):
        self.assertEqual(jobs(req(), PROJECT)[0]['seed'], jobs(req(), PROJECT)[0]['seed'])

    def test_default_model_comes_from_the_project(self):
        r = req()
        del r['models']
        self.assertEqual(jobs(r, PROJECT)[0]['model'], 'zimage')


@mock.patch.object(requests, 'installed', lambda m: True)
class Problems(unittest.TestCase):
    def test_a_good_request_has_no_problems(self):
        self.assertEqual(problems(req(), PROJECT), [])

    def test_mode_and_model_counts(self):
        self.assertTrue(problems(req(models=['zimage', 'klein']), PROJECT))
        self.assertTrue(problems(req(mode='chain'), PROJECT))
        self.assertTrue(problems(req(mode='sideways'), PROJECT))
        self.assertEqual(problems(req(mode='chain', models=['zimage', 'klein']), PROJECT), [])

    def test_unknown_model_style_and_kind(self):
        self.assertIn('Unknown model', problems(req(models=['nope']), PROJECT)[0])
        self.assertIn('Unknown style', problems(req(style='nope'), PROJECT)[0])
        self.assertTrue(problems(req(items=[{'name': 'a', 'prompt': 'b', 'kind': 'poster'}]), PROJECT))

    def test_items_are_needed(self):
        self.assertTrue(problems(req(items=[]), PROJECT))
        self.assertTrue(problems(req(items=[{'name': 'a'}]), PROJECT))

    def test_missing_starting_picture(self):
        bad = problems(req(items=[{'name': 'a', 'prompt': 'b', 'init': 'no/such/file.png'}]), PROJECT)
        self.assertIn('starting picture', bad[0])

    def test_not_installed(self):
        with mock.patch.object(requests, 'installed', lambda m: False):
            self.assertIn('not installed', problems(req(), PROJECT)[0])

    def test_wrong_shapes_give_plain_words_not_python_errors(self):
        for bad in ([], 'text', None, {'items': 'rock'}, {'items': ['rock']}, {'items': [{'name': 5, 'prompt': 'x'}]},
                    {'models': 'zimage', 'items': []}, {'looks': [1], 'items': []}, {'mode': 3, 'items': []}):
            self.assertTrue(shape(bad), bad)
            self.assertTrue(problems(bad, PROJECT), bad)


class Enqueue(unittest.TestCase):
    def test_the_same_name_in_the_same_second_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            dirs = {k: os.path.join(tmp, k.lower()) for k in ('QUEUE', 'DONE', 'FAILED', 'CANCELLED')}
            for d in dirs.values():
                os.makedirs(d)
            with mock.patch.multiple(config, **dirs):
                ids = [requests.enqueue('{"n": %d}' % n, 'same') for n in range(5)]
                self.assertEqual(len(set(ids)), 5)
                files = sorted(os.listdir(dirs['QUEUE']))
                self.assertEqual(files, sorted(i + '.json' for i in ids))  # and no .tmp file is left behind
                for n, i in enumerate(ids):
                    with open(os.path.join(dirs['QUEUE'], i + '.json'), encoding='utf-8') as f:
                        self.assertEqual(f.read(), '{"n": %d}' % n)


class Runner(unittest.TestCase):
    def test_is_runner(self):
        self.assertTrue(config.is_runner(['python.exe', 'studio.py', 'run']))
        self.assertTrue(config.is_runner([r'C:\x\python.exe', r'C:\studio\studio.py', 'run']))
        self.assertFalse(config.is_runner(['python.exe', 'studio.py', 'web']))
        self.assertFalse(config.is_runner(['python.exe', '-c', 'from studio import web']))
        self.assertFalse(config.is_runner([]))


if __name__ == '__main__':
    unittest.main()
