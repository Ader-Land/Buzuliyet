"""Registers a generated take in Voice/jobs.json. Usage: python addtake.py <take> <job_id> <model> <voice> <url> <line,line,...>"""
import io, json, os, sys
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Voice', 'jobs.json')
j = json.load(io.open(p, encoding='utf-8'))
name, job, model, voice, url, lines = sys.argv[1:7]
j[name] = {'job_id': job, 'model': model, 'voice': voice, 'lines': lines.split(','), 'url': url}
io.open(p, 'w', encoding='utf-8', newline='').write(json.dumps(j, ensure_ascii=False, indent=2))
