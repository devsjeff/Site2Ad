"""FFmpeg must stay small enough for a 512 MB server."""

from app.video.base import limit_ffmpeg


def test_every_input_and_the_output_get_a_thread_cap(monkeypatch):
    monkeypatch.delenv("FFMPEG_THREADS", raising=False)
    args = limit_ffmpeg(["/usr/bin/ffmpeg", "-y", "-i", "a.mp4", "-loop", "1", "-i", "b.png", "-c:v", "libx264", "out.mp4"])
    assert args == [
        "/usr/bin/ffmpeg", "-filter_threads", "1", "-filter_complex_threads", "1", "-y", "-threads", "1", "-i", "a.mp4",
        "-loop", "1", "-threads", "1", "-i", "b.png", "-c:v", "libx264", "-threads", "1", "out.mp4",
    ]


def test_the_cap_can_be_raised_and_other_tools_are_untouched(monkeypatch):
    monkeypatch.setenv("FFMPEG_THREADS", "4")
    assert limit_ffmpeg(["ffmpeg", "-i", "a.mp4", "out.mp4"])[-2] == "4"
    probe = ["/usr/bin/ffprobe", "-v", "error", "-i", "a.mp4"]
    assert limit_ffmpeg(probe) == probe
    monkeypatch.setenv("FFMPEG_THREADS", "many")
    assert limit_ffmpeg(["ffmpeg", "-i", "a.mp4", "out.mp4"])[-2] == "1"


def test_overlay_pictures_are_read_once_not_decoded_ahead(tmp_path):
    """A "-loop 1" input per picture made FFmpeg 7 hold hundreds of MB and killed the server at 90%."""
    from app.video.finalize import OverlaySpec, animated_overlay_args, render_layers

    layers, _ = render_layers(854, 480, OverlaySpec(name="Shop", cta="Call", captions=["One", "Two"]), tmp_path / "layers", 15.0)
    args = animated_overlay_args(tmp_path / "in.mp4", layers, 15.0, tmp_path / "out.mp4")
    assert "-loop" not in args
    assert " ".join(args).count("loop=loop=371:size=1") == len(layers)
