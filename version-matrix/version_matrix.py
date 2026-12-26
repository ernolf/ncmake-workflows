# SPDX-FileCopyrightText: 2026 [ernolf] Raphael Gradenwitz <raphael.gradenwitz@googlemail.com>
# SPDX-License-Identifier: MIT
#
# version_matrix.py - the outputs of the action version-matrix.
#
#   version_matrix.py <nextcloud-server.json> <php-schedule.json>
#
# Reads the inputs from INFO_XML, MATRIX and WITH_PHP and appends the outputs to
# the file GITHUB_OUTPUT names. Names, order and form of the outputs are those of
# nextcloud-libraries/nextcloud-version-matrix, which the workflows are written for.

import datetime
import itertools
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET


def fail(message):
    print('::error::%s' % message)
    sys.exit(1)


def minor(text):
    """'8.3' or '8.3.1' as (8, 3), so that versions compare as numbers."""
    m = re.match(r'(\d+)(?:\.(\d+))?', text)
    return (int(m.group(1)), int(m.group(2) or 0)) if m else None


def name(version):
    return '%d.%d' % version


def load_data(server_file, schedule_file):
    try:
        with open(server_file, encoding='utf-8') as f:
            server = json.load(f)['values']
        with open(schedule_file, encoding='utf-8') as f:
            schedule = json.load(f)['values']
        master = int(server['master'])
        ranges = {int(major): (minor(r['min']), minor(r['max'])) for major, r in server['php'].items()}
        released = [minor(v) for v, dates in schedule.items()
                    if datetime.date.fromisoformat(dates['start']) <= datetime.date.today()]
        if master not in ranges or not released or None in itertools.chain(released, *ranges.values()):
            raise ValueError('incomplete')
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        fail('the version data of ncmake is not in the expected form: %r' % e)
    return master, ranges, sorted(released)


def read_info(path):
    """The Nextcloud range and the PHP range of info.xml, None for a PHP limit it does not name."""
    try:
        root = ET.parse(path).getroot()
    except OSError as e:
        fail('%s cannot be read: %s' % (path, e.strerror))
    except ET.ParseError as e:
        fail('%s is no valid XML: %s' % (path, e))

    def limit(tag, attribute):
        for element in root.iterfind('.//dependencies//%s' % tag):
            if element.get(attribute):
                version = minor(element.get(attribute).strip())
                if version is None:
                    fail('%s: %s of <%s> is no version' % (path, attribute, tag))
                return version
        return None

    nextcloud = limit('nextcloud', 'min-version'), limit('nextcloud', 'max-version')
    if None in nextcloud:
        fail('%s: <nextcloud> needs min-version and max-version' % path)
    return (nextcloud[0][0], nextcloud[1][0]), (limit('php', 'min-version'), limit('php', 'max-version'))


def read_inputs():
    try:
        matrix = json.loads(os.environ.get('MATRIX', '').strip() or '{}')
    except ValueError as e:
        fail('the input matrix is no valid JSON: %s' % e)
    if not isinstance(matrix, dict) or not all(isinstance(v, list) for v in matrix.values()):
        fail('the input matrix must be a JSON object of lists')

    text = os.environ.get('WITH_PHP', '').strip() or '[]'
    with_php = [text]
    if text.startswith('['):
        try:
            # As text, a version written as the number 8.0 does not become 8.
            with_php = json.loads(text, parse_float=str, parse_int=str)
        except ValueError as e:
            fail('the input with_php is no valid JSON: %s' % e)
    for version in with_php:
        if not isinstance(version, str) or not re.fullmatch(r'\d+(\.\d+){0,2}', version):
            fail('the input with_php names %r, which is no PHP version' % (version,))
    return matrix, with_php


def product(fields):
    return [dict(zip(fields, values)) for values in itertools.product(*fields.values())]


def unique(items):
    result = []
    for item in items:
        if item not in result:
            result.append(item)
    return result


def version_id(version):
    parts = [int(p) for p in version.split('.')] + [0, 0]
    return str(parts[0] * 10000 + parts[1] * 100 + parts[2])


def in_package_sources(version):
    try:
        policy = subprocess.run(['apt-cache', 'policy', 'php%s' % version], stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True, encoding='utf-8',
                                env=dict(os.environ, LC_ALL='C'))
    except OSError:
        return False
    return 'Candidate' in policy.stdout


def main():
    master, ranges, released = load_data(sys.argv[1], sys.argv[2])
    info_xml = os.environ.get('INFO_XML', '').strip() or 'appinfo/info.xml'
    (nc_min, nc_max), (app_php_min, app_php_max) = read_info(info_xml)
    matrix, with_php = read_inputs()
    print('%s: Nextcloud %d to %d, PHP %s to %s' % (
        info_xml, nc_min, nc_max,
        name(app_php_min) if app_php_min else 'any', name(app_php_max) if app_php_max else 'any'))

    # Per server version: branch, lowest and highest PHP version of server and app.
    servers = []
    for major in range(nc_min, nc_max + 1):
        # master and every version after it have no branch of their own yet.
        branch = 'stable%d' % major if major < master else 'master'
        if min(major, master) not in ranges:
            fail('the version data of ncmake does not know Nextcloud %d' % major)
        low, high = ranges[min(major, master)]
        low = max(low, app_php_min or low)
        high = min(high, app_php_max or high)
        if low <= high:
            servers.append((branch, low, high))
            print('Nextcloud %d: %s, PHP %s to %s' % (major, branch, name(low), name(high)))
        else:
            print('Nextcloud %d: %s, no PHP version in common with the app, left out' % (major, branch))
    if not servers:
        fail('%s: no Nextcloud version of the app has a PHP version in common with it' % info_xml)

    php_low = min(low for _, low, _ in servers)
    php_high = max(high for _, _, high in servers)
    php = sorted(with_php + [name(v) for v in released if php_low <= v <= php_high])
    if not php:
        fail('no PHP version from %s to %s is released' % (name(php_low), name(php_high)))

    available = name(php_high)
    for version in php:
        if in_package_sources(version):
            available = version
    print('PHP %s, highest in the package sources: %s' % (', '.join(php), available))

    def runs(server, version):
        return server[1] <= minor(version) <= server[2]

    branch_list = [s[0] for s in servers]
    branches = unique(branch_list)
    # A branch occurs twice only as master, with the same PHP versions each time.
    by_branch = {s[0]: s for s in servers}
    extra = [{'php-versions': v, 'server-versions': 'master'} for v in with_php]

    server_matrix = product({'server-versions': branch_list, **matrix})
    for row in server_matrix:
        row['php-versions'] = name(by_branch[row['server-versions']][2])
    server_matrix += extra

    php_matrix = product({'php-versions': php, **matrix})
    for row in php_matrix:
        row['server-versions'] = next(
            (s[0] for s in reversed(servers) if runs(s, row['php-versions'])), 'master')

    full_matrix = [row for row in product({'server-versions': branch_list, 'php-versions': php, **matrix})
                   if runs(by_branch[row['server-versions']], row['php-versions'])] + extra

    ocp_matrix = []
    for row in server_matrix:
        ocp = {k: v for k, v in row.items() if k != 'server-versions'}
        ocp['ocp-version'] = 'dev-%s' % row['server-versions']
        ocp_matrix.append(ocp)

    outputs = {
        'versions': list(range(nc_max, nc_min - 1, -1)),
        'branches': branches,
        'ocp-branches': ['dev-%s' % b for b in branches],
        'php-versions': php,
        'php-min-list': [php[0]],
        'php-max-list': [php[-1]],
        'php-available-list': [available],
        'branches-min-list': [branches[0]],
        'branches-max-list': [branches[-1]],
        'php-min': php[0],
        'php-min-id': version_id(php[0]),
        'php-max': php[-1],
        'php-max-id': version_id(php[-1]),
        'php-available': available,
        'branches-min': branches[0],
        'branches-max': branches[-1],
        'matrix': {'include': server_matrix},
        'sparse-matrix': {'include': unique(php_matrix + server_matrix)},
        'full-matrix': {'include': full_matrix},
        'ocp-matrix': {'include': ocp_matrix},
    }
    with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as f:
        for key, value in outputs.items():
            if not isinstance(value, str):
                value = json.dumps(value, ensure_ascii=False, separators=(',', ':'))
            f.write('%s=%s\n' % (key, value))


main()
