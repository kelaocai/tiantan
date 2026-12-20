"""离线验收短剪口、章节和无声样例。需要同时能运行 ffmpeg 与 ffprobe。"""
import shutil
import subprocess as sp
import json
import tempfile
import unittest
from pathlib import Path

from workshop import media
from workshop.project import ROOT, FPS, Project, read, sha


class PreviewTests(unittest.TestCase):
    def test_still_index(self):
        source = ROOT/"examples"/"stills"
        idx = read(source/"index.json")
        doc = Project()
        self.assertEqual(list(idx), doc.ids)
        for k, r in idx.items():
            self.assertTrue(0 <= r["frame"] < doc.get(k).frames)
            self.assertEqual(sha(source/(k+".jpg")),r["sha256"])

    def test_single_page(self):
        from workshop.desk import compose
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)/"离线分镜.html"
            compose(Project(),target)
            page = target.read_text(encoding="utf-8")
            self.assertNotIn("/*STORY*/",page)
            self.assertNotIn("<script src=",page)
            self.assertEqual(page.count("data:image/jpeg;base64,"),91)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"需要 FFmpeg")
class MediaTests(unittest.TestCase):
    def test_split_track_is_sample_aligned(self):
        import dataclasses
        import struct
        import wave
        from types import SimpleNamespace
        from workshop.stems import prepare
        p = Project()
        s = p.get("dragon")
        with tempfile.TemporaryDirectory() as td:
            doc = SimpleNamespace(root=Path(td), ids=p.ids)
            mute = prepare(doc, s, "music")
            with wave.open(str(mute), "rb") as f:
                self.assertEqual((f.getnframes(),f.getsampwidth(),f.getnchannels(),f.getframerate()),
                                 (s.frames*2000,3,2,48000))
                self.assertFalse(any(f.readframes(f.getnframes())))
            voice = doc.root/"local"/"audio"/s.key/"voice.wav"
            voice.parent.mkdir(parents=True)
            with wave.open(str(voice), "wb") as f:
                f.setparams((1,2,48000,2,"NONE","PCM"))
                f.writeframes(struct.pack("<hh",12345,-12345))
            dry = prepare(doc, s, "voice")
            with wave.open(str(dry), "rb") as f:
                self.assertEqual(f.getnframes(),s.frames*2000)
                self.assertEqual(f.readframes(2),b"".join((v*256).to_bytes(3,"little",signed=True)*2
                                                          for v in [12345,-12345]))
                self.assertFalse(any(f.readframes(f.getnframes()-2)))
            quieter = dataclasses.replace(s,mix=dict(s.mix,voice_db=-6))
            self.assertNotEqual(dry,prepare(doc,quieter,"voice"))
            self.assertEqual(mute,prepare(doc,quieter,"music"))
            self.assertTrue(dry.exists())

    def test_examples(self):
        p=Project()
        for k in ("boards","dragon","bird"):
            path=ROOT/"examples"/"plates"/(k+".mkv")
            stream=media.verify(path,960,p.get(k).frames,"plate")["streams"]
            self.assertEqual(len(stream),1)
            self.assertEqual(stream[0]["pix_fmt"],"gbrp")

    def test_single_frame_beside_full_shot(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            p=Project()
            s=p.get("dragon")
            v,a=folder/"shot.mp4",folder/"audio.wav"
            # 使用合成测试图样和等长静音，绝不读取本机录音文件。
            sp.run([*media.FF,"-f","lavfi","-i","testsrc2=size=320x180:rate=24","-frames:v",
                    str(s.frames),*media.video_args(320),str(v)],check=True)
            with media.wave.open(str(a),"wb") as f:
                f.setparams((2,2,48000,s.frames*2000,"NONE","PCM"))
                f.writeframes(bytes(s.frames*8000))
            spans=[(0,168),(0,1),(75,77),(8,31),(0,168),(13,14),(20,23)]
            clips=p.expand([dict(shot="dragon",start=l,end=r) for l,r in spans])
            output=media.join(p,clips,{"dragon":(v,a)},320,folder/"edit.mp4","短剪口",True)
            detail=media.probe(output)
            self.assertEqual(detail["streams"][0]["duration_ts"],1000*sum(r-l for l,r in spans))
            self.assertEqual(len(detail["chapters"]),len(spans))
            self.assertEqual(output.with_suffix(".srt").read_text(encoding="utf-8"),media.srt(p,clips))


if __name__=="__main__":
    unittest.main()
