"""TURBO Leads: esecuzione locale continua, stesso backend del sito."""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
import turbo_scraper as core
from web_backend import JobManager, build_categories, completed_queries, parse_geography, select_geography

PROFILES = {'Approfondita': (100, 2, 10), 'Equilibrata': (60, 2, 5), 'Veloce': (80, 2, 2)}

def config_from_profile(profile):
    rows = parse_geography(core.get_dataset())
    mode = profile.get('p_geo', 'Tutta Italia')
    cities = select_geography(rows, mode=mode,
        zones=profile.get('p_zones', []), regions=profile.get('p_regions', []),
        provinces=[p.split(' — ', 1)[0] for p in profile.get('p_provs', [])],
        cities=profile.get('p_cities', []))
    limit = int(profile.get('p_limit', 0))
    if limit > 0:
        cities = cities[:limit]
    categories = build_categories(
        core.FITNESS if profile.get('p_allfit') else profile.get('p_presets', []),
        profile.get('p_manual', ''))
    depth = profile.get('p_depth', 'Approfondita')
    batch, workers, pages = PROFILES[depth]
    return dict(cities=cities, categories=categories, depth=depth, batch=batch,
        workers=workers, pages=pages, exclude_chains=bool(profile.get('p_exclude', True)),
        extra_brands=core.parse_items(profile.get('p_custom', '')),
        filter_mode='ampio' if profile.get('p_uncertain') else 'rigoroso')

def config_from_job(job):
    return {key: getattr(job, key) for key in
            ('categories', 'batch', 'workers', 'pages', 'filter_mode', 'depth',
             'exclude_chains', 'extra_brands')} | {'cities': job.selected_cities}

def main(argv=None):
    parser = argparse.ArgumentParser(description='Ricerca continua locale, CSV e SQLite persistenti.')
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--profilo', type=Path, help='JSON esportato dal sito')
    source.add_argument('--riprendi', action='store_true', help='Continua l’ultimo piano locale salvato')
    source.add_argument('--ripristina', type=Path, help='ZIP completo esportato dal sito')
    source.add_argument('--categoria', help='Categorie separate da virgola, oppure TUTTE per fitness')
    parser.add_argument('--utente', default='locale', help='Per importare un backup, stesso username del sito')
    parser.add_argument('--comuni', default='', help='Comuni nel formato Lecce (LE), Milano (MI)')
    parser.add_argument('--province', default='', help='Sigle separate da virgola, es. LE,BR')
    parser.add_argument('--regioni', default='', help='Regioni separate da virgola')
    parser.add_argument('--zone', default='', help='Zone del dataset, es. Nord-ovest,Nord-est')
    parser.add_argument('--escludi', default='', help='Marchi da escludere, separati da virgola')
    parser.add_argument('--includi-catene', action='store_true')
    parser.add_argument('--modalita', choices=list(PROFILES), default='Approfondita')
    args = parser.parse_args(argv)
    manager = JobManager()
    state_file = core.STATE / ('piano_locale_' + hashlib.sha256(args.utente.encode()).hexdigest()[:16] + '.json')
    if args.riprendi:
        config = json.loads(state_file.read_text(encoding='utf-8'))
    elif args.ripristina:
        previous, _ = manager.restore_portable_backup(args.utente, args.ripristina.read_bytes())
        config = config_from_job(previous)
    elif args.profilo:
        config = config_from_profile(json.loads(args.profilo.read_text(encoding='utf-8')))
    else:
        geo = any((args.comuni, args.province, args.regioni, args.zone))
        profile = dict(p_geo='Selezione mista' if geo else 'Tutta Italia',
            p_cities=core.parse_items(args.comuni), p_provs=core.parse_items(args.province.upper()),
            p_regions=core.parse_items(args.regioni), p_zones=core.parse_items(args.zone),
            p_allfit=args.categoria.upper() == 'TUTTE',
            p_manual='' if args.categoria.upper() == 'TUTTE' else args.categoria,
            p_depth=args.modalita, p_exclude=not args.includi_catene, p_custom=args.escludi)
        config = config_from_profile(profile)
    if not config['cities']:
        parser.error('Nessun comune corrisponde ai filtri.')
    core.STATE.mkdir(parents=True, exist_ok=True)
    state_file_tmp = state_file.with_suffix('.tmp')
    state_file_tmp.write_text(json.dumps(config, ensure_ascii=False), encoding='utf-8')
    state_file_tmp.replace(state_file)
    job = manager.submit(user=args.utente, **config)
    print(f'Piano: {job.n_cities} comuni, {job.search_count} ricerche.\nCSV: {job.dest}\nCtrl+C per interrompere e salvare.', flush=True)
    interrupted = False
    while True:
        try:
            with job.lock:
                done, status, found = job.done, job.status, job.found
            print(f'{completed_queries(job.base)}/{job.search_count} ricerche | {found} attività | {status}', flush=True)
            if done:
                break
            time.sleep(10)
        except KeyboardInterrupt:
            if not interrupted:
                interrupted = True
                manager.stop(args.utente)
                print('Arresto richiesto: salvo i risultati già disponibili.', flush=True)
    print(f'Risultati: {job.dest}', flush=True)
    if job.error:
        print(job.error, file=sys.stderr)
    return 130 if interrupted else (0 if not job.error and completed_queries(job.base) >= job.search_count else 1)

if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, RuntimeError, OSError, KeyError) as exc:
        print(f'Errore: {exc}', file=sys.stderr)
        raise SystemExit(1)
