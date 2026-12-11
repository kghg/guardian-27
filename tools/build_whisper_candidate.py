"""Build uploaded, reviewed source in a user-specified NEW directory (Linux CPU)."""
import argparse,hashlib,pathlib,stat,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
EXPECTED='b30a7eb598a85356d85ef31e1116b2dd22edeeb45393262cc2ee40ba64745011'
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=pathlib.Path);p.add_argument('--reviewed-source',action='store_true',required=True);a=p.parse_args();out=a.output.resolve();src=ROOT/'models/audio-candidate/whisper.cpp-1.9.6.zip'
    with src.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=EXPECTED:raise ValueError('source digest')
    out.mkdir(mode=0o700,parents=False,exist_ok=False)
    with zipfile.ZipFile(src) as z:
        entries=z.infolist()
        if len(entries)>5000 or sum(e.file_size for e in entries)>256*1024**2 or any(pathlib.PurePosixPath(e.filename).is_absolute() or '..' in pathlib.PurePosixPath(e.filename).parts or '\\' in e.filename or stat.S_ISLNK(e.external_attr>>16) for e in entries):raise ValueError('archive layout')
        z.extractall(out)
    subprocess.run(['cmake','-S',str(out/'whisper.cpp-1.9.6'),'-B',str(out/'build'),'-DCMAKE_BUILD_TYPE=Release','-DBUILD_SHARED_LIBS=OFF','-DGGML_NATIVE=OFF','-DGGML_OPENMP=OFF','-DWHISPER_BUILD_TESTS=OFF','-DWHISPER_BUILD_SERVER=OFF','-DWHISPER_CURL=OFF'],check=True)
    subprocess.run(['cmake','--build',str(out/'build'),'--target','whisper-cli','-j2'],check=True)
    binary=out/'build/bin/whisper-cli'
    with binary.open('rb') as f:print('Locally built executable SHA256:',hashlib.file_digest(f,'sha256').hexdigest())
if __name__=='__main__':main()
