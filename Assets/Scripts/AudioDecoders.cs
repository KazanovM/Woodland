using System;
using System.Collections.Generic;
using System.IO;
using System.Threading.Tasks;
using UnityEngine;
using NAudio.Wave;
using NAudio.Wave.SampleProviders;

/// <summary>
/// Decoders for music formats Unity does not import natively.
/// M4A is decoded through Windows Media Foundation (NAudio.Wasapi).
/// MIDI is parsed (SMF format 0/1) and rendered by a small built-in synth.
/// </summary>
public static class AudioDecoders
{
    public sealed class DecodeJob
    {
        public volatile bool Done;
        public bool Ok;
        public float[] Samples;
        public int Channels = 1;
        public int SampleRate = 44100;
        public string Error = "";
    }

    public static bool IsMidi(string path)
    {
        string e = Path.GetExtension(path).ToLowerInvariant();
        return e == ".mid" || e == ".midi";
    }

    public static bool IsM4a(string path)
    {
        string e = Path.GetExtension(path).ToLowerInvariant();
        return e == ".m4a";
    }

    public static DecodeJob StartM4a(string path)
    {
        var job = new DecodeJob();
        Task.Run(() =>
        {
            try
            {
                using (var reader = new MediaFoundationReader(path))
                {
                    var provider = reader.ToSampleProvider();
                    int channels = Math.Max(1, provider.WaveFormat.Channels);
                    int sr = provider.WaveFormat.SampleRate;
                    var all = new List<float>(Math.Min(20_000_000, (int)Math.Min(int.MaxValue, reader.Length / 2)));
                    var buf = new float[sr * channels];
                    long cap = (long)sr * channels * 60 * 20; // safety cap: 20 minutes
                    while (true)
                    {
                        int n = provider.Read(buf, 0, buf.Length);
                        if (n <= 0) break;
                        for (int i = 0; i < n && all.Count < cap; i++) all.Add(buf[i]);
                        if (all.Count >= cap) break;
                    }
                    if (all.Count == 0) { job.Error = "MediaFoundationReader returned no samples"; }
                    else
                    {
                        job.Samples = all.ToArray();
                        job.Channels = channels;
                        job.SampleRate = sr;
                        job.Ok = true;
                    }
                }
            }
            catch (Exception e)
            {
                job.Error = e.GetType().Name + ": " + e.Message;
            }
            job.Done = true;
        });
        return job;
    }

    public static DecodeJob StartMidi(string path)
    {
        var job = new DecodeJob();
        Task.Run(() =>
        {
            try
            {
                float[] samples;
                int sr;
                string err;
                if (MidiSynth.TryRender(path, out samples, out sr, out err))
                {
                    job.Samples = samples;
                    job.Channels = 1;
                    job.SampleRate = sr;
                    job.Ok = true;
                }
                else job.Error = err;
            }
            catch (Exception e)
            {
                job.Error = e.GetType().Name + ": " + e.Message;
            }
            job.Done = true;
        });
        return job;
    }

    public static AudioClip MakeClip(string name, DecodeJob job)
    {
        if (job == null || !job.Ok || job.Samples == null || job.Samples.Length == 0) return null;
        int channels = Math.Max(1, job.Channels);
        int frames = job.Samples.Length / channels;
        if (frames <= 0) return null;
        var clip = AudioClip.Create(name, frames, channels, job.SampleRate, false);
        if (!clip.SetData(job.Samples, 0)) return null;
        return clip;
    }
}

/// <summary>Very small Standard MIDI File reader with a built-in oscillator renderer.</summary>
public static class MidiSynth
{
    struct Tempo { public long Tick; public int MicrosecondsPerQuarter; }
    struct NoteStart { public long Tick; public int Velocity; }
    struct Note { public long StartTick, EndTick; public int Channel, Key, Velocity, Program; }
    struct Raw { public long Tick; public byte Kind, Channel, A, B; }

    const int SampleRate = 22050;
    const int DefaultTempo = 500000;

    public static bool TryRender(string path, out float[] samples, out int rate, out string error)
    {
        samples = null; rate = SampleRate; error = "";
        try
        {
            byte[] data = File.ReadAllBytes(path);
            if (data.Length < 14 || data[0] != (byte)'M' || data[1] != (byte)'T' || data[2] != (byte)'h' || data[3] != (byte)'d')
            { error = "not a Standard MIDI File"; return false; }
            int tracks = (data[10] << 8) | data[11];
            int division = (data[12] << 8) | data[13];
            if ((division & 0x8000) != 0 || division == 0) { error = "SMPTE time division is not supported"; return false; }
            if (tracks <= 0) tracks = 1;

            var raws = new List<Raw>(1024);
            var tempos = new List<Tempo> { new Tempo { Tick = 0, MicrosecondsPerQuarter = DefaultTempo } };
            int pos = 14;
            int parsedTracks = 0;
            for (int track = 0; track < tracks && pos + 8 <= data.Length; track++)
            {
                while (pos + 8 <= data.Length && !(data[pos] == (byte)'M' && data[pos + 1] == (byte)'T'
                    && data[pos + 2] == (byte)'r' && data[pos + 3] == (byte)'k'))
                {
                    int skip = (data[pos + 4] << 24) | (data[pos + 5] << 16) | (data[pos + 6] << 8) | data[pos + 7];
                    pos += 8 + Math.Max(0, skip);
                }
                if (pos + 8 > data.Length) break;
                int len = (data[pos + 4] << 24) | (data[pos + 5] << 16) | (data[pos + 6] << 8) | data[pos + 7];
                pos += 8;
                int end = Math.Min(data.Length, pos + len);
                long tick = 0;
                byte running = 0;
                while (pos < end)
                {
                    tick += ReadVar(data, ref pos, end);
                    if (pos >= end) break;
                    byte b = data[pos++];
                    if (b < 0x80)
                    {
                        if (running == 0) break;
                        pos--;
                        b = running;
                    }
                    else if (b < 0xF0) running = b;
                    else if (b == 0xFF)
                    {
                        running = 0;
                        if (pos >= end) break;
                        byte meta = data[pos++];
                        int mlen = ReadVar(data, ref pos, end);
                        if (meta == 0x51 && mlen == 3 && pos + 3 <= end)
                        {
                            int tempo = (data[pos] << 16) | (data[pos + 1] << 8) | data[pos + 2];
                            if (tempo > 0) tempos.Add(new Tempo { Tick = tick, MicrosecondsPerQuarter = tempo });
                        }
                        pos = Math.Min(end, pos + mlen);
                    }
                    else if (b == 0xF0 || b == 0xF7)
                    {
                        running = 0;
                        int slen = ReadVar(data, ref pos, end);
                        pos = Math.Min(end, pos + slen);
                    }
                    else
                    {
                        // System common/real-time bytes are unusual in SMF; skip one data byte if present.
                        running = 0;
                        if (b < 0xF0 && pos < end) pos++;
                    }
                    if (b < 0xF0 && b != 0xFF)
                    {
                        int hi = b & 0xF0;
                        if (hi == 0x80 || hi == 0x90 || hi == 0xA0 || hi == 0xB0 || hi == 0xE0)
                        {
                            if (pos + 2 > end) break;
                            raws.Add(new Raw { Tick = tick, Kind = b, Channel = (byte)(b & 0x0F), A = data[pos++], B = data[pos++] });
                        }
                        else if (hi == 0xC0 || hi == 0xD0)
                        {
                            if (pos + 1 > end) break;
                            raws.Add(new Raw { Tick = tick, Kind = b, Channel = (byte)(b & 0x0F), A = data[pos++], B = 0 });
                        }
                    }
                    if (raws.Count > 200000) { error = "too many MIDI events"; return false; }
                }
                pos = end;
                parsedTracks++;
            }
            if (raws.Count == 0) { error = "MIDI contains no channel events"; return false; }

            tempos.Sort((a, b) => a.Tick.CompareTo(b.Tick));
            raws.Sort((a, b) => a.Tick.CompareTo(b.Tick));
            var notes = new List<Note>(1024);
            var stacks = new Dictionary<int, NoteStart>[16];
            for (int c = 0; c < 16; c++) stacks[c] = new Dictionary<int, NoteStart>();
            var programs = new int[16];
            var programAt = new List<KeyValuePair<long, int>>[16];
            for (int c = 0; c < 16; c++) programAt[c] = new List<KeyValuePair<long, int>>();

            for (int i = 0; i < raws.Count; i++)
            {
                var e = raws[i];
                int hi = e.Kind & 0xF0;
                if (hi == 0xC0) { programs[e.Channel] = e.A; programAt[e.Channel].Add(new KeyValuePair<long, int>(e.Tick, e.A)); }
                else if (hi == 0x90 && e.B > 0)
                {
                    stacks[e.Channel][e.A] = new NoteStart { Tick = e.Tick, Velocity = e.B };
                }
                else if (hi == 0x80 || (hi == 0x90 && e.B == 0))
                {
                    NoteStart start;
                    if (stacks[e.Channel].TryGetValue(e.A, out start) && e.Tick > start.Tick)
                    {
                        int program = 0;
                        var plist = programAt[e.Channel];
                        for (int k = 0; k < plist.Count && plist[k].Key <= start.Tick; k++) program = plist[k].Value;
                        notes.Add(new Note { StartTick = start.Tick, EndTick = e.Tick, Channel = e.Channel,
                            Key = e.A, Velocity = start.Velocity, Program = program });
                        stacks[e.Channel].Remove(e.A);
                    }
                }
            }
            if (notes.Count == 0) { error = "MIDI contains no note on/off pairs"; return false; }

            double[] tempoTicks = new double[tempos.Count];
            double[] tempoSeconds = new double[tempos.Count];
            double sec = 0;
            for (int i = 0; i < tempos.Count; i++)
            {
                if (i > 0)
                {
                    sec += (tempos[i].Tick - tempos[i - 1].Tick) * tempos[i - 1].MicrosecondsPerQuarter / 1_000_000.0 / division;
                }
                tempoTicks[i] = tempos[i].Tick;
                tempoSeconds[i] = sec;
            }
            Func<long, double> toSeconds = tk =>
            {
                int lo = 0, hi = tempos.Count - 1;
                while (lo < hi)
                {
                    int mid = (lo + hi + 1) / 2;
                    if (tempos[mid].Tick <= tk) lo = mid; else hi = mid - 1;
                }
                return tempoSeconds[lo] + (tk - tempos[lo].Tick) * tempos[lo].MicrosecondsPerQuarter / 1_000_000.0 / division;
            };

            double maxEnd = 0;
            for (int i = 0; i < notes.Count; i++)
            {
                double en = toSeconds(notes[i].EndTick);
                if (en > maxEnd) maxEnd = en;
            }
            double duration = Math.Min(900.0, maxEnd + 0.35);
            int total = (int)Math.Min(20_000_000, Math.Ceiling(duration * SampleRate));
            if (total <= 0) { error = "empty MIDI duration"; return false; }
            var mix = new float[total];
            var rng = new System.Random(1234567);
            for (int ni = 0; ni < notes.Count; ni++)
            {
                var n = notes[ni];
                double start = toSeconds(n.StartTick);
                double end = Math.Min(duration, toSeconds(n.EndTick));
                if (end <= start) continue;
                int i0 = (int)(start * SampleRate);
                int i1 = Math.Min(total, (int)(end * SampleRate));
                float vel = n.Velocity / 127f;
                if (n.Channel == 9)
                {
                    // Simple percussive click/noise for the GM drum channel.
                    int len = Math.Min(i1 - i0, (int)(0.055 * SampleRate));
                    for (int s = 0; s < len; s++)
                    {
                        float env = (1f - s / (float)len);
                        env *= env;
                        mix[i0 + s] += ((float)rng.NextDouble() * 2f - 1f) * env * vel * 0.20f;
                    }
                    continue;
                }
                double freq = 440.0 * Math.Pow(2.0, (n.Key - 69) / 12.0);
                double phase = 0;
                int noteLen = Math.Max(1, i1 - i0);
                float amp = vel * 0.15f;
                int attack = Math.Min(noteLen, (int)(0.012 * SampleRate));
                int release = Math.Min(noteLen, (int)(0.09 * SampleRate));
                double twoPi = Math.PI * 2.0;
                int timbre = n.Program / 8;
                for (int s = 0; s < noteLen; s++)
                {
                    double v;
                    double ph = twoPi * freq * (s / (double)SampleRate);
                    if (timbre == 0) v = Math.Sin(ph) + 0.28 * Math.Sin(2 * ph) + 0.10 * Math.Sin(3 * ph);
                    else if (timbre == 1) v = Math.Sin(ph) + 0.42 * Math.Sin(2.01 * ph);
                    else if (timbre == 2 || timbre == 3) v = Math.Sin(ph) + 0.30 * Math.Sin(2 * ph) + 0.12 * Math.Sin(3 * ph);
                    else if (timbre == 4) v = Math.Sin(ph) + 0.22 * Math.Sin(2 * ph) + 0.18 * Math.Sin(3 * ph) + 0.08 * Math.Sin(4 * ph);
                    else v = Math.Sin(ph) + 0.18 * Math.Sin(2 * ph) + 0.07 * Math.Sin(3 * ph);
                    float env = 1f;
                    if (s < attack) env = s / (float)Math.Max(1, attack);
                    if (s > noteLen - release) env *= (noteLen - s) / (float)Math.Max(1, release);
                    // slight decay over the note to keep dense chords controlled
                    env *= 1f - 0.35f * (float)s / noteLen;
                    mix[i0 + s] += (float)v * amp * env;
                    phase += twoPi * freq / SampleRate;
                }
            }
            float peak = 0.0001f;
            for (int i = 0; i < mix.Length; i++) peak = Math.Max(peak, Math.Abs(mix[i]));
            float norm = 0.86f / peak;
            for (int i = 0; i < mix.Length; i++) mix[i] *= norm;
            // short fade in/out to avoid clicks at loop boundaries
            int fade = Math.Min(400, mix.Length / 4);
            for (int i = 0; i < fade; i++)
            {
                float f = i / (float)fade;
                mix[i] *= f;
                mix[mix.Length - 1 - i] *= f;
            }
            samples = mix;
            rate = SampleRate;
            return true;
        }
        catch (Exception e)
        {
            error = e.GetType().Name + ": " + e.Message;
            return false;
        }
    }

    static int ReadVar(byte[] d, ref int p, int end)
    {
        int value = 0;
        for (int i = 0; i < 4 && p < end; i++)
        {
            byte b = d[p++];
            value = (value << 7) | (b & 0x7F);
            if ((b & 0x80) == 0) break;
        }
        return value;
    }
}
