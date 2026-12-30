using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;
using Random = UnityEngine.Random;

public class AudioManager : MonoBehaviour
{
    public static AudioManager I { get; private set; }
    public const float MusicBoost = 5f; // +14 dB above the raw AudioSource before its volume

    AudioSource sfx, amb;
    AudioSource musicPlayer;
    MusicGainFilter musicGain;

    readonly List<string> musicFiles = new List<string>();
    string musicSignature = null;
    Coroutine musicRoutine;
    AudioClip loadedMusicClip;
    int musicIndex = -1;
    float playerMusicVolume = 0.30f;
    float nextScan;

    /// Folder beside Woodland.exe (or the project root when testing in the Editor).
    public static string MusicFolderPath
    {
        get
        {
            string data = Application.dataPath;
            string parent = Path.GetDirectoryName(data);
            return Path.Combine(string.IsNullOrEmpty(parent) ? data : parent, "Music");
        }
    }

    void Awake()
    {
        I = this;
        // Keep the clock, playlist coroutine and audio running when minimized or
        // unfocused. This prevents a window focus change from looking like the
        // end of a track (which used to advance the playlist).
        Application.runInBackground = true;
        sfx = gameObject.AddComponent<AudioSource>();
        sfx.playOnAwake = false;
        amb = gameObject.AddComponent<AudioSource>();
        amb.playOnAwake = false;
        amb.loop = true;
        amb.volume = 0.4f;
        amb.clip = Resources.Load<AudioClip>("Audio/ambient");
        if (amb.clip != null) amb.Play();

        // The PCM gain filter lives on its own child so it never processes SFX
        // or the nature ambience.
        var musicObject = new GameObject("MusicPlayer");
        musicObject.transform.SetParent(transform, false);
        musicPlayer = musicObject.AddComponent<AudioSource>();
        musicPlayer.playOnAwake = false;
        musicPlayer.loop = false;
        musicPlayer.spatialBlend = 0f;
        musicPlayer.volume = 1f;
        musicGain = musicObject.AddComponent<MusicGainFilter>();
        musicGain.gain = playerMusicVolume * MusicBoost;
    }

    void OnApplicationFocus(bool hasFocus)
    {
        if (musicPlayer == null) return;
        Debug.Log("[Woodland] music focus=" + hasFocus + " playing=" + musicPlayer.isPlaying
            + " time=" + musicPlayer.time.ToString("0.00"));
    }

    void Start()
    {
        RefreshMusicPlaylist(true);
    }

    void Update()
    {
        // Drop-in folder: also notices files added/removed while the game is open.
        nextScan -= Time.unscaledDeltaTime;
        if (nextScan <= 0f)
        {
            nextScan = 1.5f;
            RefreshMusicPlaylist(false);
        }
    }

    AudioClip C(string n) => Resources.Load<AudioClip>("Audio/" + n);

    public void Play(string n, float vol = 1f, float jitter = 0.08f)
    {
        var c = C(n);
        if (c == null) return;
        sfx.pitch = 1f + Random.Range(-jitter, jitter);
        sfx.PlayOneShot(c, vol);
    }

    public void Hit() => Play("hit" + Random.Range(1, 4), 0.9f, 0.12f);
    public void Crack() => Play("crack", 1f, 0.05f);
    public void Fall() => Play("wood_fall", 0.8f, 0.1f);
    public void Coin() => Play("coin", 0.8f, 0.05f);
    public void LevelUp() => Play("levelup", 0.9f, 0f);

    public void ApplyVolumes(float master, float music, float effects, float playerMusic)
    {
        AudioListener.volume = Mathf.Clamp01(master);
        if (amb != null) amb.volume = 0.45f * Mathf.Clamp01(music);
        if (sfx != null) sfx.volume = Mathf.Clamp01(effects);
        playerMusicVolume = Mathf.Clamp01(playerMusic);
        // AudioSource.volume is capped at 1, so the >100% loudness comes from the
        // dedicated PCM stage: slider 100% = +14 dB boost, default 30% = 0.9 gain.
        if (musicPlayer != null) musicPlayer.volume = 1f;
        if (musicGain != null) musicGain.gain = playerMusicVolume * MusicBoost;
    }

    static AudioType AudioTypeFor(string path)
    {
        switch (Path.GetExtension(path).ToLowerInvariant())
        {
            case ".mp3": return AudioType.MPEG;
            case ".ogg": return AudioType.OGGVORBIS;
            case ".wav": return AudioType.WAV;
            default: return AudioType.UNKNOWN;
        }
    }

    static bool IsSupportedMusic(string path)
    {
        return AudioTypeFor(path) != AudioType.UNKNOWN || AudioDecoders.IsM4a(path) || AudioDecoders.IsMidi(path);
    }

    void RefreshMusicPlaylist(bool force)
    {
        string folder = MusicFolderPath;
        var found = new List<string>();
        var signature = new StringBuilder();
        try
        {
            Directory.CreateDirectory(folder);
            var entries = new DirectoryInfo(folder).GetFiles("*", SearchOption.TopDirectoryOnly);
            Array.Sort(entries, (a, b) => string.Compare(a.Name, b.Name, StringComparison.OrdinalIgnoreCase));
            for (int i = 0; i < entries.Length; i++)
            {
                var entry = entries[i];
                if (!IsSupportedMusic(entry.FullName)) continue;
                found.Add(entry.FullName);
                // Size and write time catch files that are still being copied in.
                signature.Append(entry.Name).Append(':').Append(entry.Length).Append(':').Append(entry.LastWriteTimeUtc.Ticks).Append('\n');
            }
        }
        catch (Exception e)
        {
            Debug.LogWarning("[Woodland] music folder scan failed: " + e.Message);
        }

        string sig = signature.ToString();
        if (!force && sig == musicSignature) return;
        musicSignature = sig;

        if (musicRoutine != null)
        {
            StopCoroutine(musicRoutine);
            musicRoutine = null;
        }
        if (musicPlayer != null)
        {
            musicPlayer.Stop();
            musicPlayer.clip = null;
            musicPlayer.loop = false;
        }
        if (loadedMusicClip != null)
        {
            Destroy(loadedMusicClip);
            loadedMusicClip = null;
        }
        musicFiles.Clear();
        musicFiles.AddRange(found);
        musicIndex = -1;
        Debug.Log("[Woodland] music scan folder=" + folder + " files=" + musicFiles.Count
            + " extensions=mp3,ogg,wav,m4a,mid,midi volume=" + playerMusicVolume.ToString("0.##")
            + " boost=" + MusicBoost.ToString("0.##") + "x gain=" + (playerMusicVolume * MusicBoost).ToString("0.##"));

        if (musicFiles.Count > 0) musicRoutine = StartCoroutine(MusicPlaylistLoop());
    }

    IEnumerator MusicPlaylistLoop()
    {
        int failures = 0;
        while (true)
        {
            if (musicFiles.Count == 0) yield break;
            musicIndex = (musicIndex + 1) % musicFiles.Count;
            string path = musicFiles[musicIndex];
            string fileName = Path.GetFileName(path);
            AudioClip clip = null;

            if (AudioDecoders.IsM4a(path) || AudioDecoders.IsMidi(path))
            {
                bool midi = AudioDecoders.IsMidi(path);
                var job = midi ? AudioDecoders.StartMidi(path) : AudioDecoders.StartM4a(path);
                while (!job.Done) yield return null;
                if (job.Ok) clip = AudioDecoders.MakeClip("Music_" + fileName, job);
                if (clip == null)
                    Debug.LogWarning("[Woodland] music cannot decode "
                        + (midi ? "MIDI" : "M4A") + " file=" + fileName + " error=" + job.Error);
                else
                    Debug.Log("[Woodland] music decoded file=" + fileName + " format="
                        + (midi ? "MIDI-synth" : "M4A-MediaFoundation") + " length="
                        + clip.length.ToString("0.0") + "s channels=" + clip.channels
                        + " freq=" + clip.frequency);
            }
            else
            {
                string url = null;
                try { url = new Uri(path).AbsoluteUri; }
                catch (Exception e) { Debug.LogWarning("[Woodland] music bad path " + fileName + ": " + e.Message); }
                if (!string.IsNullOrEmpty(url))
                {
                    AudioType type = AudioTypeFor(path);
                    using (UnityWebRequest request = UnityWebRequestMultimedia.GetAudioClip(url, type))
                    {
                        yield return request.SendWebRequest();
                        if (request.result == UnityWebRequest.Result.Success)
                        {
                            clip = DownloadHandlerAudioClip.GetContent(request);
                            if (clip != null && clip.length <= 0.01f)
                            {
                                Destroy(clip);
                                clip = null;
                            }
                        }
                        if (clip == null)
                            Debug.LogWarning("[Woodland] music cannot load file=" + fileName + " error="
                                + request.error + " response=" + request.responseCode);
                    }
                }
            }

            if (clip != null && clip.length > 0.01f)
            {
                failures = 0;
                loadedMusicClip = clip;
                musicPlayer.clip = clip;
                musicPlayer.loop = musicFiles.Count == 1;
                musicPlayer.volume = 1f;
                musicGain.gain = Mathf.Clamp01(playerMusicVolume) * MusicBoost;
                musicPlayer.Play();
                Debug.Log("[Woodland] music PLAYING file=" + fileName + " length=" + clip.length.ToString("0.0")
                    + "s channels=" + clip.channels + " freq=" + clip.frequency
                    + " playlist=" + musicFiles.Count + " loop=" + musicPlayer.loop
                    + " slider=" + playerMusicVolume.ToString("0.##")
                    + " boost=" + MusicBoost.ToString("0.##") + "x gain=" + musicGain.gain.ToString("0.##"));
                // The persistent AudioManager keeps playing while the window is
                // minimized/unfocused. If the source ever pauses mid-track,
                // resume the same clip instead of advancing the playlist.
                while (true)
                {
                    if (musicPlayer.isPlaying) { yield return null; continue; }
                    if (musicPlayer.clip != null && musicPlayer.time > 0.05f
                        && musicPlayer.time < clip.length - 0.1f)
                    {
                        musicPlayer.UnPause();
                        yield return null;
                        continue;
                    }
                    if (musicPlayer.loop)
                    {
                        // A looping source that stopped at its last frame restarts
                        // from the beginning instead of freezing the playlist.
                        if (musicPlayer.time >= clip.length - 0.1f) musicPlayer.Play();
                        yield return null;
                        continue;
                    }
                    break;
                }
                Debug.Log("[Woodland] music track ended file=" + fileName);
                musicPlayer.clip = null;
                if (loadedMusicClip == clip)
                {
                    Destroy(clip);
                    loadedMusicClip = null;
                }
                continue;
            }

            failures++;
            if (failures >= musicFiles.Count)
            {
                Debug.LogWarning("[Woodland] music playlist has no playable tracks");
                yield break;
            }
            yield return new WaitForSecondsRealtime(0.5f);
        }
    }
}
