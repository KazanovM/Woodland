using System.IO;
using UnityEngine;
using UnityEngine.Video;

/// In-game ambience v3 (painting-based loop).
///
/// The whole 30-second background was pre-rendered from the user's painting:
/// drifting clouds, wind in foliage and grass, chimney smoke, the attic shutter,
/// a flock of birds and wind-blown leaves. Hare, tractor, babushka, butterflies
/// and the foreground flower layer were deliberately removed from this loop.
///
/// It is played with VideoPlayer into a RenderTexture on a far world quad, so the
/// detailed gameplay sprites (stump, firewood, log, axe — no hand) and the HUD
/// remain in front of it. The old background sprite is only a poster until frame 0 arrives.
public class AmbientDirector : MonoBehaviour
{
    // Legacy fields read by GameManager.DayNight (speech bubble). Intentionally off.
    public bool speechVisible = false;
    public string speechText = "";
    public Vector3 speechWorld;

    VideoPlayer vp;
    RenderTexture rt;
    GameObject quad;
    RenderTextureFormat rtFormat = RenderTextureFormat.ARGB32;
    GameObject poster;
    bool frameShown;
    bool videoReady;
    float playStartedAt;
    float reportTimer;
    int lastW = -1, lastH = -1;
    float lastOrtho = -1f;

    const float ArtW = 20f;            // 1280 px / 64 ppu
    const float ArtH = 8.4375f;        // 540 px / 64 ppu

    void Awake()
    {
        var cam = Camera.main;
        if (cam == null)
        {
            Debug.LogError("[Woodland] ambient video: no main camera");
            return;
        }
        poster = GameObject.Find("Background");
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color32(37, 96, 137, 255);

        rt = new RenderTexture(1280, 540, 0, rtFormat);
        rt.name = "WoodlandAmbientLoop";
        rt.filterMode = FilterMode.Point;
        rt.wrapMode = TextureWrapMode.Clamp;
        rt.useMipMap = false;
        rt.autoGenerateMips = false;
        rt.Create();

        // Sprites/Default is always present (every sprite uses it) and, crucially,
        // is two-sided. Unlit/Texture culls the quad's back face in some camera setups.
        Shader sh = Shader.Find("Sprites/Default");
        if (sh == null) sh = Shader.Find("Unlit/Texture");
        var mat = new Material(sh);
        mat.name = "WoodlandAmbientQuad";
        mat.mainTexture = rt;
        mat.renderQueue = 1000;

        quad = GameObject.CreatePrimitive(PrimitiveType.Quad);
        quad.name = "Ambient Video Screen";
        Destroy(quad.GetComponent<Collider>());
        quad.transform.SetParent(cam.transform, false);
        quad.transform.localPosition = new Vector3(0f, 0f, 20f);
        quad.transform.localRotation = Quaternion.identity;
        var mr = quad.GetComponent<MeshRenderer>();
        mr.sharedMaterial = mat;
        mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        mr.receiveShadows = false;
        mr.sortingOrder = -1000;

        string path = Path.Combine(Application.streamingAssetsPath, "woodland_ambience_loop.mp4");
        Debug.Log("[Woodland] ambient video path=" + path + " exists=" + File.Exists(path));
        if (!File.Exists(path))
        {
            Debug.LogError("[Woodland] ambient video missing; showing static background poster");
            return;
        }

        vp = gameObject.AddComponent<VideoPlayer>();
        vp.playOnAwake = false;
        vp.source = VideoSource.Url;
        vp.url = path;
        // RenderTexture mode is the one that actually updates the supplied RT
        // in a Windows player. APIOnly would require an extra blit every frame.
        vp.renderMode = VideoRenderMode.RenderTexture;
        vp.targetTexture = rt;
        vp.isLooping = true;
        vp.waitForFirstFrame = true;
        vp.skipOnDrop = true;
        vp.playbackSpeed = 1f;
        vp.audioOutputMode = VideoAudioOutputMode.None;
        vp.prepareCompleted += OnPrepared;
        vp.frameReady += OnFrameReady;
        vp.errorReceived += OnVideoError;
        vp.Prepare();

        UpdateLayout();
        Debug.Log("[Woodland] ambient video preparing");
    }

    void OnPrepared(VideoPlayer v)
    {
        videoReady = true;
        Debug.Log("[Woodland] ambient video prepared " + v.width + "x" + v.height
                  + " frames=" + v.frameCount + " fps=" + v.frameRate);
        playStartedAt = Time.unscaledTime;
        v.Play();
        // The poster is hidden by Update once the playhead actually moves (and
        // earlier by frameReady where the backend supports it).
    }

    void OnFrameReady(VideoPlayer v, long frameIndex)
    {
        HidePoster();
    }

    void HidePoster()
    {
        if (frameShown) return;
        frameShown = true;
        if (poster != null) poster.SetActive(false);
        Debug.Log("[Woodland] ambient video visible; poster off");
    }

    void OnVideoError(VideoPlayer v, string msg)
    {
        Debug.LogError("[Woodland] ambient video error: " + msg);
    }

    void UpdateLayout()
    {
        var cam = Camera.main;
        if (cam == null || quad == null) return;
        int w = Screen.width, h = Screen.height;
        if (w == lastW && h == lastH && Mathf.Approximately(cam.orthographicSize, lastOrtho)) return;
        lastW = w; lastH = h; lastOrtho = cam.orthographicSize;

        float viewH = cam.orthographicSize * 2f;
        float viewW = viewH * cam.aspect;
        // cover the view without distorting the artwork (same safe-crop as a
        // pixel-perfect 16:9 centre on narrow windows, full 21:9 on wide ones)
        float s = Mathf.Max(viewW / ArtW, viewH / ArtH);
        quad.transform.localScale = new Vector3(ArtW * s, ArtH * s, 1f);
        Debug.Log("[Woodland] ambient video layout " + w + "x" + h + " aspect=" + cam.aspect.ToString("0.###")
                  + " quad=" + (ArtW * s).ToString("0.##") + "x" + (ArtH * s).ToString("0.##"));
    }

    void Update()
    {
        if (quad == null) return;
        UpdateLayout();
        if (!videoReady) return;
        if (vp.isPlaying && vp.frame >= 0) HidePoster();
        if (!vp.isPlaying && Time.unscaledTime - playStartedAt > 4f)
        {
            // Recovery for a rare pause after alt-tab / display change. Do not
            // hammer Play during the short start-up phase (that delays frame 0).
            playStartedAt = Time.unscaledTime;
            vp.Play();
        }
        reportTimer -= Time.unscaledDeltaTime;
        if (reportTimer <= 0f)
        {
            reportTimer = 5f;
            if (vp.isPlaying)
                Debug.Log("[Woodland] ambient video playing frame=" + vp.frame + " time=" + vp.time.ToString("0.0"));
        }
    }

    void OnDestroy()
    {
        if (vp != null)
        {
            vp.prepareCompleted -= OnPrepared;
            vp.frameReady -= OnFrameReady;
            vp.errorReceived -= OnVideoError;
            vp.Stop();
        }
        if (rt != null) rt.Release();
    }
}
