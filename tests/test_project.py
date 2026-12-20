"""标准库验收。所有写入发生在临时目录，既不接触用户的本地素材，也不启用三维渲染。"""
import copy
import dataclasses
import math
import shutil
import tempfile
import unittest
from pathlib import Path

from workshop.project import Project, ROOT, RATE, FPS, digest, name, read, sha, write
from workshop.cache import Store
from workshop.media import srt, srt_time
from workshop.optics import camera_values
from workshop.world import blocks, stage_key
from components import addresses
from part_edits import apply, windows


class EditTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.doc = Project()

    def test_original_clock(self):
        d = self.doc.validate()
        self.assertEqual((d["frames"], d["shots"], d["chapters"]), (14400, 91, 20))
        self.assertEqual(RATE // FPS, 2000)

    def test_selection(self):
        a, b, c = self.doc.select("boards,64-65")
        self.assertEqual([a.shot, b.shot, c.shot], ["boards","dragon","bird"])
        self.assertEqual(a.until, b.at)
        self.assertEqual(c.until, sum(t.frames for t in (a,b,c)))
        self.assertTrue(all(c.chapter=="well" for c in self.doc.select("chapter:well")))

    def test_invalid_edit(self):
        for sel in ("0", "61-59", "92", "../source", "edit:../outside", "64,"):
            with self.subTest(sel=sel), self.assertRaises(ValueError):
                self.doc.select(sel)
        for l,r in ((0,169),(5,5),(-10,9),(2,1),(1.,4),(False,1)):
            with self.subTest(l=l,r=r), self.assertRaises(ValueError):
                self.doc.expand([dict(shot="dragon",start=l,end=r)])

    def test_captions_trim_and_repeat(self):
        c = dict(shot="dragon", start=65, end=80)
        clips = self.doc.expand([c,c])
        rows = list(self.doc.subtitles(clips))
        self.assertEqual([(l,r) for l,r,t in rows], [(0,12),(12,15),(15,27),(27,30)])
        self.assertIn("00:00:00,500 --> 00:00:00,625", srt(self.doc,clips))
        self.assertEqual(srt_time(14400), "00:10:00,000")

    def test_invalid_captions_and_sources(self):
        s = self.doc.get("dragon")
        for field, change in (
            ("text", dict(subtitles=[dict(start=0,end=55,text="甲"),dict(start=54,end=56,text="乙")])),
            ("text", dict(citation=["没有三行"])),
            ("meta", dict(sources=["missing-reference"])),
            ("mix", dict(voice_db=math.nan)),
            ("scene", dict(camera=[dict(frame=2,lens=-2),dict(frame=1,lens=36)])),
            ("scene", dict(camera=[dict(frame=9,rig=14)])),
            ("scene", dict(parts=[dict(id="p-11111111111111-01",offset=[1,2,3,4])])),
        ):
            other = dataclasses.replace(s, **{field:dict(getattr(s,field),**change)})
            with self.subTest(change=change), self.assertRaises(ValueError):
                other.validate(self.doc.refs)

    def test_reference_edition(self):
        clips = self.doc.select("edit:workbench")
        self.assertEqual(clips[-1].until, 257)
        self.assertEqual(sum(c.frames*2000 for c in clips), 514000)

    def test_curves(self):
        s = self.doc.get("dragon")
        edited = dataclasses.replace(s, scene=dict(s.scene,camera=[dict(frame=10,lens=32),dict(frame=20,lens=42)]))
        edited.validate(self.doc.refs)
        rows = edited.rows()
        self.assertEqual([rows[q][7] for q in (0,10,13,20,29)], [32,32,35,42,42])
        self.assertEqual([r[0] for r in rows], [r[0] for r in s.rows()])

    def test_camera_round_trip(self):
        orig = [0,0,0,10,0,4,10,45,0,0,0,1,2]
        blender = dict(frame=0, x=0,y=0,z=10,aim_x=0,aim_y=4,aim_z=10,up_x=0,up_y=0,up_z=1,lens=45,focus=4)
        resolved = camera_values(orig, blender)
        self.assertEqual((resolved["up_y"],resolved["up_z"],resolved["focus"]), (1,2,0))
        moved = camera_values(orig,dict(blender,x=1,aim_x=1,lens=47))
        self.assertEqual((moved["x"],moved["aim_x"],moved["lens"]), (1,1,47))

    def test_shutter_boundary(self):
        original = self.doc.get("dragon").rows()
        for i, delta in [(0,[0]), (23,[0]), (24,[0,1]), (41,[1]), (167,[6])]:
            rows = copy.deepcopy(original)
            rows[i][7] += .1
            changed = [j for j,(a,b) in enumerate(zip(blocks(original),blocks(rows))) if a!=b]
            self.assertEqual(changed,delta)

    def test_adjust_one_segment(self):
        from workshop.adjust import adjust
        s = self.doc.get("dragon")
        original = s.rows()
        take = adjust(s,50,68,lens=.9,offset=(.02,0,0),stops=1.)
        rows = take.rows()
        self.assertEqual(rows[:50]+rows[68:],original[:50]+original[68:])
        self.assertEqual(rows[60][13],original[60][13]*2.)
        self.assertAlmostEqual(rows[60][7],original[60][7]+.9)
        self.assertAlmostEqual(rows[60][4]-rows[60][1],original[60][4]-original[60][1])
        self.assertEqual([j for j,(a,b) in enumerate(zip(blocks(rows),blocks(original))) if a!=b],[2])
        with self.assertRaises(ValueError):
            adjust(s,-1,3,stops=1)
        with self.assertRaises(ValueError):
            adjust(s,5,8,lens=-200).rows()

    def test_components(self):
        base = [1,0,0,1,0,1,0,2,0,0,1,3]
        item = [0,"立柱","木作",base,[[3,125]],[[3,*base]],True,False,0]
        keys = list(addresses([item, item]))
        self.assertEqual(len(set(keys)),2)
        self.assertEqual(list(addresses([[43,*item[1:]]]))[0], keys[0])
        command = dict(id=keys[0],offset=[.2,1,0],delay=2)
        shot = apply(item,command)
        self.assertEqual(shot[4], [[5,125]])
        self.assertEqual((shot[3][3],shot[5][0][4],shot[5][0][8]),(1.2,1.2,3))
        self.assertEqual(item[3], base)
        self.assertEqual(item[4],[[3,125]])
        self.assertEqual(apply(item, dict(hide=True))[4], [])
        win = windows(dict(ids=["a","b"],cuts=[0,5,7]), {"b":[command]},keys)
        self.assertEqual(win, {0:[(120,168,command)]})


class LocalTests(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        root = self.root = Path(sandbox.name)
        for f in ("project.json","sources.json"):
            shutil.copy(ROOT/f,root/f)
        shutil.copytree(ROOT/"src", root/"src", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(ROOT/"shots"/"dragon", root/"shots"/"dragon")
        self.doc = Project(root)
        self.store = Store(self.doc,960,deep=True)
        self.s = self.doc.get("dragon")

    def test_layer_boundaries(self):
        a, s = self.store, self.s
        base = a.plate(s)
        say = dataclasses.replace(s,mix=dict(s.mix,voice_db=-6))
        cite = dataclasses.replace(s,text=dict(s.text,citation=["甲","乙","丙"]))
        color = dataclasses.replace(s,scene=dict(s.scene,grade="off"))
        for alt in (say,cite,color):
            self.assertEqual(base,a.plate(alt))
        self.assertNotEqual(a.audio(s),a.audio(say))
        self.assertEqual(a.audio(cite),a.audio(s))
        self.assertEqual(a.picture(s,base),a.picture(say,base))
        self.assertNotEqual(a.picture(s,base),a.picture(cite,base))
        self.assertNotEqual(a.picture(s,base),a.picture(color,base))
        clean = Store(self.doc,960,bare=True)
        self.assertEqual(clean.picture(s,base),clean.picture(cite,base))

    def test_weather_dependency(self):
        engine = self.store.engine
        change = dict(engine,weather="updated")
        clean = stage_key(self.s,engine,960)
        self.assertEqual(clean,stage_key(self.s,change,960))
        rainy = Project().get("storm")
        self.assertNotEqual(stage_key(rainy,engine,960),stage_key(rainy,change,960))

    def test_fork_inherits_until_changed(self):
        a, s = self.store, self.s
        t = a.plan(s.key)[0]
        stub = self.root/"stub"
        stub.write_bytes(b"abcd")
        a.register(t,stub)
        v = self.doc.variant("dragon","dragon-b")
        p = a.plan(v.key)[0]
        self.assertTrue(p.valid)
        self.assertEqual(p.path,t.path)
        with self.assertRaises(ValueError):
            self.doc.variant("dragon","dragon-b")
        before = s.rows()
        altered = dict(v.scene,camera=[dict(frame=j,lens=row[7]+(j==35)) for j,row in enumerate(before)])
        write(v.path/"scene.json", altered)
        fork = Store(Project(self.root)).plan(v.key)[0]
        self.assertFalse(fork.valid)
        self.assertEqual(fork.changed,(1,))
        self.assertEqual(fork.previous,t.path)
        self.assertNotEqual(fork.path,t.path)

    def test_same_size_corruption(self):
        stage = self.root/"sample"
        stage.write_bytes(b"abcd")
        task = self.store.plan("dragon")[0]
        self.store.register(task,stage)
        self.assertTrue(self.store.plan("dragon")[0].valid)
        task.path.write_bytes(b"abce")
        self.assertFalse(self.store.plan("dragon")[0].valid)

    def test_cold_build_orders_relief_after_paint(self):
        from unittest.mock import patch
        from workshop.world import build_world
        with patch("workshop.world.sp.run") as calls:
            build_world(self.doc)
        names=[c.args[0][1] for c in calls.call_args_list]
        self.assertLess(names.index("src/textures.py"),names.index("src/build.py"))
        self.assertLess(names.index("src/longfeng.py"),names.index("src/build.py"))

    def test_single_paint_layer_does_not_change_another_shot(self):
        from workshop import paint
        folder = self.root/"local"/"paint"
        base, snd = self.store.plate(self.s), self.store.audio(self.s)
        (folder/"bird").mkdir(parents=True)
        (folder/"bird"/"gilt.png").write_bytes(b"b")
        self.assertEqual(self.store.plate(self.s), base)
        (folder/"dragon").mkdir()
        (folder/"dragon"/"gilt.png").write_bytes(b"gold")
        after = self.store.plate(self.s)
        self.assertNotEqual(base, after)
        self.assertEqual(self.store.audio(self.s), snd)
        child = dataclasses.replace(self.s, meta=dict(self.s.meta, id="closer", variant_of="dragon"))
        self.assertEqual(self.store.plate(child),after)
        (folder/"closer").mkdir()
        (folder/"closer"/"gilt.png").write_bytes(b"bronze")
        self.assertNotEqual(self.store.plate(child),after)
        self.assertEqual(self.store.plate(self.s),after)
        self.assertEqual(paint.layers(self.root,child)["gilt"].read_bytes(), b"bronze")
        (folder/"_all").mkdir()
        (folder/"_all"/"beam.png").write_bytes(b"beam")
        self.assertNotEqual(Store(self.doc).plate(self.s),after)

    def test_examples_are_independent(self):
        folder = ROOT/"examples"/"plates"
        meta = read(folder/"manifest.json")
        for key in ("boards","dragon","bird"):
            self.assertEqual(meta[key]["sha256"],sha(folder/(key+".mkv")))
            self.assertEqual(meta[key]["input"],self.store.plate(Project().get(key)))


if __name__ == "__main__":
    unittest.main()
