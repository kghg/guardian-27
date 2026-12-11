"""Generate Swift/Kotlin test drivers directly from the shared JSON vectors. No dependencies/network."""
import json, pathlib, shutil, subprocess, tempfile, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
policy=json.loads((ROOT/'contracts/policy_cases.json').read_text());regions=json.loads((ROOT/'contracts/regions_cases.json').read_text())
def q(s):return json.dumps(s,ensure_ascii=False)
def main():
    count=0; skipped=0
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d)
        if shutil.which('swiftc'):
            lines=['import Foundation']
            for r in policy:
                req='['+','.join(map(q,r['required']))+']';ev='['+','.join(q(k)+':'+q(v) for k,v in r['evidence'].items())+']' if r['evidence'] else '[:]'
                lines.append(f'precondition(GuardianPolicy.decide(required: {req}, evidence: {ev}) == {q(r["expected"])})')
            for r in regions:lines.append(f'precondition(GuardianPolicy.regions(width: {r["width"]}, height: {r["height"]}) == '+('nil' if r['expected'] is None else json.dumps(r['expected']))+')')
            lines.append('print("Swift vectors PASS")');(d/'main.swift').write_text('\n'.join(lines))
            subprocess.run(['swiftc',str(ROOT/'platform/apple/PortablePolicy.swift'),str(d/'main.swift'),'-o',str(d/'check')],check=True,timeout=60);subprocess.run([str(d/'check')],check=True);count+=1
        else:print('NOT RUN: swiftc unavailable');skipped+=1
        if shutil.which('kotlinc') and shutil.which('java'):
            lines=['fun main() {']
            for r in policy:
                req='listOf('+','.join(map(q,r['required']))+')';ev='mapOf('+','.join(q(k)+' to '+q(v) for k,v in r['evidence'].items())+')'
                lines.append(f'check(GuardianPolicy.decide({req},{ev}) == {q(r["expected"])})')
            for r in regions:
                expected='null' if r['expected'] is None else 'listOf('+','.join('listOf('+','.join(map(str,x))+')' for x in r['expected'])+')' if r['expected'] else 'emptyList<List<Int>>()'
                lines.append(f'check(GuardianPolicy.regions({r["width"]},{r["height"]}) == {expected})')
            lines+=['println("Kotlin vectors PASS")','}'];(d/'Main.kt').write_text('\n'.join(lines))
            subprocess.run(['kotlinc',str(ROOT/'platform/android/PortablePolicy.kt'),str(d/'Main.kt'),'-include-runtime','-d',str(d/'check.jar')],check=True,timeout=90);subprocess.run(['java','-jar',str(d/'check.jar')],check=True);count+=1
        else:print('NOT RUN: Kotlin/JVM unavailable');skipped+=1
    print(f'{count} native-language vector suites, {skipped} skipped; no mobile SDK tests');return 2 if skipped else 0
if __name__=='__main__':sys.exit(main())
