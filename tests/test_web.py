"""Tests for what the web page may put in the queue (studio/web.py add, cancel, result). The queue folders point at
a temporary folder, so nothing touches the real queue, and no model has to be installed.

    .venv\\Scripts\\python.exe -m unittest
"""
import json, os, tempfile, unittest
from unittest import mock

from studio import config, requests, web


def req(**kw):
    base = {'project': 'demo', 'title': 'Desert rocks', 'mode': 'single', 'models': ['zimage'],
            'items': [{'name': 'rock', 'kind': 'sprite', 'prompt': 'a rock'}]}
    base.update(kw)
    return base


def items(**kw):
    return [dict({'name': 'rock', 'kind': 'sprite', 'prompt': 'a rock'}, **kw)]


class WebCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        self.dirs = {k: os.path.join(self.tmp, k.lower()) for k in ('QUEUE', 'DONE', 'FAILED', 'CANCELLED', 'LOGS', 'PROJECTS')}
        for d in self.dirs.values():
            os.makedirs(d)
        self.root = os.path.join(self.tmp, 'game')
        os.makedirs(os.path.join(self.root, 'art'))
        with open(os.path.join(self.root, 'art', 'tree.png'), 'wb') as f:
            f.write(b'not really a picture')
        with open(os.path.join(self.tmp, 'secret.png'), 'wb') as f:
            f.write(b'outside the project')
        with open(os.path.join(self.dirs['PROJECTS'], 'demo.json'), 'w', encoding='utf-8') as f:
            json.dump({'name': 'Demo', 'root': self.root, 'default_model': 'zimage', 'styles': {'cartoon': {}}}, f)
        with open(os.path.join(self.dirs['PROJECTS'], 'elsewhere.json'), 'w', encoding='utf-8') as f:
            json.dump({'name': 'Elsewhere'}, f)  # a broken project file: no root
        for patch in (mock.patch.multiple(config, STATUS=os.path.join(self.tmp, 'status.json'),
                                          LOCK=os.path.join(self.tmp, 'runner.lock'), **self.dirs),
                      mock.patch.object(requests, 'installed', lambda m: True),
                      mock.patch.object(web, 'installed', lambda m: True)):
            patch.start()
            self.addCleanup(patch.stop)

    def queue(self):
        return sorted(os.listdir(self.dirs['QUEUE']))


class Add(WebCase):
    def test_check_only_counts_and_queues_nothing(self):
        out = web.add(req(mode='compare', models=['zimage', 'klein'], count=2), dry=True)
        self.assertEqual(out, {'ok': True, 'pictures': 4})
        self.assertEqual(self.queue(), [])
        self.assertFalse(os.path.exists(os.path.join(self.root, 'art-incoming')))  # a check creates no folders

    def test_chain_counts_the_drafts_too(self):
        self.assertEqual(web.add(req(mode='chain', models=['zimage', 'klein']), dry=True)['pictures'], 2)

    def test_add_writes_the_request(self):
        out = web.add(req(), dry=False)
        self.assertTrue(out['ok'])
        self.assertEqual(self.queue(), [out['id'] + '.json'])
        with open(os.path.join(self.dirs['QUEUE'], out['id'] + '.json'), encoding='utf-8') as f:
            self.assertEqual(json.load(f), req())
        self.assertTrue(out['id'].endswith('-desert-rocks'))

    def test_same_title_twice_keeps_both(self):
        a, b, c = (web.add(req(), dry=False)['id'] for _ in range(3))
        self.assertEqual(len({a, b, c}), 3)
        self.assertEqual(len(self.queue()), 3)

    def test_things_that_are_not_requests(self):
        for bad in (None, [], 'x', 5, {}, {'project': 'nope'}, {'project': 'demo'}, {'project': ['demo']},
                    req(items='rock'), req(items=['rock']), req(items=[]), req(title=7), req(title='  '),
                    req(models='zimage'), req(mode=['single']), req(looks=[1])):
            out = web.add(bad, dry=False)
            self.assertFalse(out['ok'], bad)
            self.assertTrue(out['problems'] and all(isinstance(p, str) for p in out['problems']), bad)
        self.assertEqual(self.queue(), [])

    def test_a_broken_project_file_gives_a_message(self):
        out = web.add(req(project='elsewhere'), dry=True)
        self.assertFalse(out['ok'])
        self.assertIn('elsewhere', out['problems'][0])

    def test_numbers_must_be_in_range(self):
        for bad in (req(count=0), req(count=21), req(count=1.5), req(count='2'), req(count=True), req(size=100),
                    req(size=4096), req(size=[1024]), req(size=[1024, 99999]), req(size='big'),
                    req(mode='chain', models=['zimage', 'klein'], chain_denoise=1.5), req(retries=99),
                    req(items=items(denoise=2)), req(items=items(seed=-1)), req(items=items(seed='7')),
                    req(items=items(size=10)), req(items=items(big='yes')), req(items=items(turn='left')),
                    req(items=items() * 201)):
            self.assertFalse(web.add(bad, dry=True)['ok'], bad)
        for good in (req(count=20), req(size=[1344, 768]), req(size=512), req(items=items(seed=42, turn=90, big=True)),
                     req(mode='chain', models=['zimage', 'klein'], chain_denoise=0.45)):
            self.assertTrue(web.add(good, dry=True)['ok'], good)

    def test_names_cannot_leave_the_folder(self):
        for name in ('../evil', '..\\evil', 'a/b', 'C:evil', 'rock{0}', 'rock{model.__class__}', 'rock{look!r}', '{', 'a*b', 'é'):
            self.assertFalse(web.add(req(items=items(name=name)), dry=True)['ok'], name)
        for name in ('rock', 'rock 2', 'rock_2.b', 'rock-{model}', 'rock-{look}'):
            self.assertTrue(web.add(req(items=items(name=name)), dry=True)['ok'], name)

    def test_a_look_value_cannot_leave_the_folder(self):
        bad = req(looks={'zimage': '..\\..\\evil'}, items=items(name='rock-{look}'))
        self.assertFalse(web.add(bad, dry=True)['ok'])
        self.assertFalse(web.add(req(items=items(name='rock-{look}', look='../x')), dry=True)['ok'])
        self.assertTrue(web.add(req(looks={'zimage': 48}, items=items(name='rock-{look}')), dry=True)['ok'])

    def test_two_items_with_one_file_name(self):
        twice = req(items=items() + items(prompt='another rock'))
        out = web.add(twice, dry=True)
        self.assertFalse(out['ok'])
        self.assertIn('same file name', out['problems'][0])
        same_after_filling = req(mode='compare', models=['zimage', 'klein'],
                                 items=items(name='rock') + items(name='rock-{model}'))
        self.assertFalse(web.add(same_after_filling, dry=True)['ok'])

    def test_starting_picture_must_be_a_picture_inside_the_project(self):
        self.assertTrue(web.add(req(items=items(init='art/tree.png', denoise=0.6)), dry=True)['ok'])
        outside = os.path.join(self.tmp, 'secret.png')
        for init in (outside, '../secret.png', 'art/../../secret.png', '\\\\server\\share\\x.png', '//server/share/x.png',
                     '/secret.png', 'C:secret.png', 'art/missing.png', 'art', 'demo.json'):
            out = web.add(req(items=items(init=init)), dry=True)
            self.assertFalse(out['ok'], init)
            self.assertEqual(len(out['problems']), 1, out['problems'])  # one clear sentence, not the same thing twice


class CancelAndResult(WebCase):
    def test_cancel_moves_the_file(self):
        rid = web.add(req(), dry=False)['id']
        self.assertEqual(web.result(rid)['state'], 'waiting')
        self.assertEqual(web.cancel(rid), {'ok': True})
        self.assertEqual(self.queue(), [])
        self.assertEqual(os.listdir(self.dirs['CANCELLED']), [rid + '.json'])
        self.assertEqual(web.result(rid)['state'], 'cancelled')
        self.assertFalse(web.cancel(rid)['ok'])
        self.assertFalse(web.cancel('')['ok'])
        self.assertFalse(web.cancel('..\\..\\status')['ok'])

    def test_the_request_the_runner_is_taking_cannot_be_cancelled(self):
        first = web.add(req(title='a'), dry=False)['id']
        second = web.add(req(title='b'), dry=False)['id']
        with mock.patch.object(web, 'runner_running', lambda: True):
            self.assertFalse(web.cancel(first)['ok'])      # first in line: the runner may be opening it right now
            self.assertEqual(web.cancel(second), {'ok': True})
            s = web.state()
            self.assertEqual([(q['id'], q['locked']) for q in s['queue']], [(first, True)])
        self.assertEqual(web.cancel(first), {'ok': True})  # the runner is not working: anything can be cancelled

    def test_result_states(self):
        self.assertEqual(web.result('no-such-request')['state'], 'unknown')
        self.assertEqual(web.result('')['state'], 'unknown')
        with open(os.path.join(self.dirs['DONE'], 'r1.result.json'), 'w', encoding='utf-8') as f:
            json.dump({'title': 'Done one', 'project': 'demo', 'mode': 'single', 'finished': '2026-01-01T10:00:00',
                       'pictures': [{'file': 'a__v1.png', 'status': 'ok'}, {'file': 'b__v1.png', 'status': 'flagged'},
                                    {'file': 'a-draft__v1.png', 'status': 'ok'}]}, f)
        self.assertEqual(web.result('r1')['state'], 'finished')
        with open(os.path.join(self.dirs['FAILED'], 'r2.json'), 'w', encoding='utf-8') as f:
            json.dump(req(title='Broken'), f)
        with open(os.path.join(self.dirs['FAILED'], 'r2.error.txt'), 'w', encoding='utf-8') as f:
            f.write('The model "x" is not installed yet')
        out = web.result('r2')
        self.assertEqual((out['state'], out['title'], out['reason']), ('failed', 'Broken', 'The model "x" is not installed yet'))
        s = web.state()
        self.assertEqual(s['done'], [{'id': 'r1', 'title': 'Done one', 'project': 'demo', 'mode': 'single',
                                      'finished': '2026-01-01T10:00:00', 'pictures': 2, 'flagged': 1}])
        self.assertEqual(s['done_total'], 1)
        self.assertEqual([(f['id'], f['title']) for f in s['failed']], [('r2', 'Broken')])

    def test_a_drawing_request_says_so(self):
        rid = web.add(req(mode='chain', models=['zimage', 'klein']), dry=False)['id']
        with open(config.STATUS, 'w', encoding='utf-8') as f:
            json.dump({'state': 'starting', 'request': rid}, f)
        with open(os.path.join(self.dirs['LOGS'], rid + '.progress.json'), 'w', encoding='utf-8') as f:
            json.dump({'rock-draft__v1': {'file': 'rock-draft__v1.png', 'status': 'ok'}}, f)
        with mock.patch.object(web, 'runner_running', lambda: True):
            out = web.result(rid)
        self.assertEqual((out['state'], out['expected'], len(out['pictures'])), ('drawing', 2, 1))

    def test_odd_files_in_the_queue_do_not_break_the_page(self):
        for name, text in (('a.json', '[1, 2]'), ('b.json', 'not json'), ('c.json', '"text"'), ('d.json', '{"items": 5}')):
            with open(os.path.join(self.dirs['QUEUE'], name), 'w', encoding='utf-8') as f:
                f.write(text)
        with open(config.STATUS, 'w', encoding='utf-8') as f:
            f.write('[]')
        self.assertEqual([q['items'] for q in web.state()['queue']], [0, 0, 0, 0])
        self.assertEqual(web.result('a')['state'], 'waiting')

    def test_setup_lists_projects_and_marks_broken_ones(self):
        projects = {p['key']: p for p in web.setup()['projects']}
        self.assertEqual(projects['demo']['problem'], '')
        self.assertEqual(projects['demo']['styles'], ['cartoon'])
        self.assertTrue(projects['elsewhere']['problem'])

    def test_pictures_only_come_from_the_project_folders(self):
        self.assertIsNone(web.picture('demo', 'nothing.png', 'processed', False))
        self.assertIsNone(web.picture('demo', '../../secret.png', 'processed', False))
        self.assertIsNone(web.picture('demo', 'x.png', 'raw', False))
        self.assertIsNone(web.picture('elsewhere', 'x.png', 'processed', False))
        self.assertIsNone(web.picture('nope', 'x.png', 'processed', False))
        self.assertFalse(os.path.exists(os.path.join(self.root, 'art-incoming')))  # looking creates no folders
        folder = os.path.join(self.root, 'art-incoming', 'processed')
        os.makedirs(folder)
        with open(os.path.join(folder, 'x.png'), 'wb') as f:
            f.write(b'PNG bytes')
        data, tag = web.picture('demo', 'x.png', 'processed', False)
        self.assertEqual(data, b'PNG bytes')
        self.assertTrue(tag.startswith('"'))


if __name__ == '__main__':
    unittest.main()
