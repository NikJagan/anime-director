"""Bind independent listening evidence to a constant-frame-rate cut and cue sheet.

This tool checks records. It does not evaluate the sound or grant a creative PASS.
"""
import argparse
import csv
from datetime import date
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

FIELDS = ('listener', 'benchmark_range_and_technique', 'matched_comparison',
          'stereo', 'effects_isolation', 'words_and_score', 'mono_small_speaker',
          'handset_status', 'joins_and_orphans', 'measurements_and_flags')
TYPES = {'miss', 'hit', 'power', 'gesture', 'quiet', 'other'}
DETAILS = ('lead', 'perspective', 'material_or_clearance', 'after')
HEADER = 'start,end,sound,kind,job,file,source and licence,note'.split(',')


def filled(value):
    return (isinstance(value, str) and value.strip().casefold()
            not in {'', '-', '?', 'todo', 'tbd', 'n/a', 'pending', 'unknown', 'unheard',
                    'not tested', 'pass', 'ok', 'none', 'unverified'})


def fingerprint(path):
    with path.open('rb') as stream:
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
        return digest.hexdigest()


def identity(cut, cues, action):
    raw = subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_entries',
        'stream=codec_type,avg_frame_rate,nb_frames', '-of', 'json', str(cut)])
    streams = json.loads(raw)['streams']
    if not any(s['codec_type'] == 'audio' for s in streams):
        raise ValueError('An audible export is required')
    video = next((s for s in streams if s['codec_type'] == 'video'), None)
    if not video or not video.get('nb_frames'):
        raise ValueError('Provide a constant-frame-rate review video with a frame count')
    fps, frames = Fraction(video['avg_frame_rate']), int(video['nb_frames'])
    if fps <= 0 or frames <= 0:
        raise ValueError('Invalid video timebase')
    return dict(cut_sha256=fingerprint(cut), cues_sha256=fingerprint(cues),
                frames=frames, fps=str(fps), action=action)


def blank(binding):
    row = dict(kind='', before=None, frame=None, end=None, contact=None,
               sound_frame=None, delay_reason='', cue_rows=[], **dict.fromkeys(DETAILS, ''))
    return dict(binding=binding, **dict.fromkeys(FIELDS, ''), events=[row],
                strongest_frame=None, exclusive_detail='', open_issues=[],
                independent_full_listen=False)


def seconds(value):
    if not re.fullmatch(r'(?:\d+:){0,2}\d+(?:\.\d+)?', value):
        raise ValueError('Invalid cue time ' + value)
    parts = list(map(Fraction, value.split(':')))
    if any(part >= 60 for part in parts[1:]):
        raise ValueError('Invalid cue time ' + value)
    return sum(x * 60 **i for i, x in enumerate(reversed(parts)))


def cue_checks(path, binding, errors):
    fps = Fraction(binding['fps'])
    ranges, uses = {}, {}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != HEADER:
            errors.append('Use templates/cues.csv columns in order')
            return ranges
        for i, row in enumerate(reader, 1):
            label = f'Cue {i}'
            if None in row or any(not filled(row[k]) for k in HEADER[:5]):
                errors.append(label + ' missing timing, sound, kind or job')
                continue
            start, end = seconds(row['start']), seconds(row['end'])
            if not start < end <= binding['frames']/fps + Fraction(1, 1000):
                errors.append(label + ' outside cut or reversed')
            ranges[i] = (start*fps, end*fps)
            kind = row['kind'].strip().lower()
            if kind == 'silence':
                if row['file']:
                    errors.append(label + ' silence cannot contain a source')
                continue
            source = row['source and licence'] or ''
            stamp = re.search(r'\b\d{4}-\d\d-\d\d\b', source)
            if not stamp or not filled(source.replace(stamp[0], '')):
                errors.append(label + ' needs source, licence and YYYY-MM-DD')
            else:
                date.fromisoformat(stamp[0])
            if not filled(row['file']) or not (path.parent / row['file']).is_file():
                errors.append(label + ' source file missing')
            elif kind in {'effects', 'effect', 'fx', 'sfx', 'foley'}:
                uses.setdefault((path.parent / row['file']).resolve(), []).append(
                    (i, (row['note'] or '').strip().lower()))
    if not ranges:
        errors.append('Empty cue sheet')
    for group in uses.values():
        if len(group) < 2:
            continue
        notes = set()
        for i, note in group:
            if note in notes or not (re.search(r'signature:\s*\S.*variation:\s*\S', note)
                                     or re.search(r'source range:\s*\d', note)):
                errors.append(f'Cue {i} needs a distinct signature variation or source range')
            notes.add(note)
    return ranges


def issues(record, binding, cues):
    if not isinstance(record, dict) or record.get('binding') != binding:
        return ['Stale or missing cut, cue sheet, timebase or action setting']
    errors = ['Missing ' + k for k in FIELDS if not filled(record.get(k))]
    if record.get('independent_full_listen') is not True:
        errors.append('Independent full listen required')
    if record.get('open_issues') != []:
        errors.append('Resolve all open issues')
    ranges = cue_checks(cues, binding, errors)
    events = record.get('events')
    if not isinstance(events, list) or not events:
        return errors + ['No events']
    physical = set()
    for i, row in enumerate(events, 1):
        label = f'Event {i} '
        if not isinstance(row, dict) or not isinstance(row.get('kind'), str) or row['kind'] not in TYPES:
            errors.append(label + 'invalid kind')
            continue
        kind = row['kind']
        if any(not filled(row.get(k)) for k in DETAILS):
            errors.append(label + 'missing perspective, lead, material or recovery')
        a, f, b = [row.get(k) for k in ('before', 'frame', 'end')]
        if not all(type(x) is int for x in (a, f, b)) or not 0 <= a <= f <= b < binding['frames']:
            errors.append(label + 'invalid picture frames')
            continue
        if kind in {'hit', 'miss', 'power'}:
            physical.add(f)
        if row.get('contact') is not (kind == 'hit'):
            errors.append(label + 'contact true only for a hit or lock')
        onset = row.get('sound_frame')
        if kind == 'quiet':
            if onset is not None:
                errors.append(label + 'quiet must have no onset')
            onset = f
        elif type(onset) is not int or not a <= onset <= b:
            errors.append(label + 'invalid sound frame')
            continue
        if kind == 'hit' and abs(f-onset) > 1 and not filled(row.get('delay_reason')):
            errors.append(label + f'contact offset {onset-f:+d} frames needs a reason')
        ids = row.get('cue_rows')
        if not isinstance(ids, list) or not ids or any(type(n) is not int or n not in ranges for n in ids):
            errors.append(label + 'missing or unknown cue rows')
        elif not any(lo < onset+1 and hi > onset for lo, hi in (ranges[n] for n in ids)):
            errors.append(label + 'no linked cue at sound frame')
    if physical and not binding['action']:
        errors.append('Use --action for physical events')
    if binding['action'] and (type(record.get('strongest_frame')) is not int
                              or record['strongest_frame'] not in physical
                              or not filled(record.get('exclusive_detail'))):
        errors.append('Name the strongest physical event frame and exclusive detail')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('new', 'check'))
    for arg in ('cut', 'cues', 'record'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('--action', action='store_true')
    args = parser.parse_args()
    try:
        binding = identity(args.cut, args.cues, args.action)
        if args.mode == 'new':
            with args.record.open('x', encoding='utf-8') as out:
                json.dump(blank(binding), out, indent=2)
            print('Draft created. HOLD until reviewed.')
            return 0
        errors = issues(json.loads(args.record.read_text(encoding='utf-8-sig')), binding, args.cues)
    except (OSError, ValueError, csv.Error, subprocess.CalledProcessError, KeyError,
            TypeError, ZeroDivisionError) as exc:
        errors = [str(exc)]
    if errors:
        print('HOLD', *errors, sep='\n', file=sys.stderr)
        return 1
    print('EVIDENCE COMPLETE. Independent listening verdict still required.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
