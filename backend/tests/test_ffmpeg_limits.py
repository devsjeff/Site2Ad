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
