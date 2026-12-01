import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
import turbo_locale as local
import turbo_scraper as core
import threading

class LocalTests(unittest.TestCase):
    def test_import_profile_preserves_options(self):
        dataset = [{'nome':'Lecce','provincia':{'sigla':'LE','nome':'Lecce'},
                    'regione':{'nome':'Puglia'},'zona':{'nome':'Sud'},'popolazione':1}]
        profile = dict(local.DEFAULT_PROFILE, p_geo='Comuni',
                       p_cities=['Lecce (LE)'], p_manual='autonoleggio, agenzia di noleggio moto',
                       p_custom='Avis,Hertz', p_uncertain=True)
        with mock.patch.object(core,'get_dataset',return_value=dataset):
            config = local.config_from_profile(profile)
        self.assertEqual(config['categories'],['autonoleggio','agenzia di noleggio moto'])
        self.assertEqual(config['extra_brands'],['Avis','Hertz'])
        self.assertEqual(config['cities'][0]['name'],'Lecce')
        self.assertEqual(config['filter_mode'],'ampio')
        self.assertEqual(config['batch'],0)

    def test_default_rental_profile(self):
        dataset = [{'nome':'Lecce','provincia':{'sigla':'LE','nome':'Lecce'},
                    'regione':{'nome':'Puglia'},'zona':{'nome':'Sud'},'popolazione':1}]
        with mock.patch.object(core,'get_dataset',return_value=dataset):
            config = local.config_from_profile(local.DEFAULT_PROFILE)
        self.assertEqual(len(config['categories']), 4)
        self.assertEqual(len(core.search_variants(config['categories'], config['depth'])), 6)
        self.assertIn('agenzia di noleggio scooter', config['categories'])
        self.assertIn('National Car Rental', config['extra_brands'])
        self.assertEqual(len(config['extra_brands']), 12)
        self.assertTrue(config['exclude_chains'])
        self.assertEqual(config['filter_mode'], 'rigoroso')
        self.assertEqual(config['batch'], 0)

    def test_rental_brand_variations(self):
        for name, brand in [('Sicily by Car Lecce','sicilybycar'),
                            ('Galdieri Rent Roma','galdierirent'),
                            ('Facile Rent Milano','facilerent')]:
            self.assertFalse(core.brand_verdict({'name':name},True,[brand])[0])
        self.assertTrue(core.brand_verdict({'name':'Autonoleggio Salento'},True,['sicilybycar'])[0])

    def test_unlimited_batch_allowed_only_locally(self):
        from web_backend import JobManager
        config = dict(user='locale', cities=[dict(name='Lecce',prov='LE')],
                      categories=['autonoleggio'], batch=0, workers=2, pages=10,
                      filter_mode='rigoroso', depth='Approfondita')
        with self.assertRaises(ValueError):
            JobManager().submit(**config)
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)/'state'
            base.mkdir()
            with mock.patch.object(core,'make_plan',return_value=(base, Path(td)/'out.csv')), \
                 mock.patch('web_backend.threading.Thread') as thread:
                job = local.LocalJobManager().submit(**config)
                self.assertEqual(job.batch, 0)
                thread.return_value.start.assert_called_once()

    def test_export_prefers_sqlite_and_throttles(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td)
            with sqlite3.connect(str(base/'progress.sqlite3')) as db:
                db.execute('CREATE TABLE places(name, categories, address, phone, phone_intl, website, email, place_id, cid, query)')
                db.execute('INSERT INTO places VALUES(?,?,?,?,?,?,?,?,?,?)',
                    ('Autonoleggio Locale','Car rental agency','Via Roma 1, 73100 Lecce LE, Italia',
                     '0832123456','','','','id1','cid1','autonoleggio in Lecce, LE'))
            job=SimpleNamespace(base=base,dest=base/'result.csv',categories=['autonoleggio'],
                filter_mode='rigoroso',exclude_chains=True,extra_brands=['Avis'],
                lock=threading.RLock(),found=0,raw_count=0,rejected=0)
            manager=local.LocalJobManager()
            manager._update(job, base/'missing.csv', None)
            self.assertEqual(job.found,1)
            self.assertIn('0832123456',job.dest.read_text(encoding='utf-8-sig'))
            with mock.patch.object(core,'write_normalized') as writer:
                manager._update(job, base/'missing.csv', None)
                writer.assert_not_called()
            manager._update(job, base/'missing.csv', base/'excluded.csv')
            self.assertTrue((base/'excluded.csv').exists())

    def test_saved_local_plan_is_selected_without_arguments(self):
        with tempfile.TemporaryDirectory() as td:
            import hashlib
            base=Path(td)
            p=base/('piano_locale_'+hashlib.sha256(b'locale').hexdigest()[:16]+'.json')
            config=dict(cities=[dict(name='Lecce',prov='LE')],categories=['autonoleggio'],
                        depth='Approfondita',batch=100,workers=2,pages=10,exclude_chains=True,
                        extra_brands=['Avis'],filter_mode='rigoroso')
            p.write_text(json.dumps(config),encoding='utf-8')
            with mock.patch.object(core,'STATE',base), mock.patch.object(local,'default_profile') as fallback:
                self.assertEqual(local.main(['--piano']),0)
                fallback.assert_not_called()

if __name__ == '__main__':
    unittest.main()
