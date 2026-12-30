using UnityEngine;

/// Free-mouse axe (build25).
/// Click the axe at rest to pick it up: the cursor is hidden and the axe follows
/// the mouse. LMB performs a short overhead chop, RMB/Esc puts the axe back.
/// Damage is dealt only when the steel blade's hull actually intersects the
/// seated log's hull during the descending part of that chop.
public class AxeController : MonoBehaviour
{
    public static AxeController I { get; private set; }
    public bool IsHeld => held;

    const float ArtPpu = 64f;

    // Native 256 px texture, pivot (128,128). These hulls are measured from the
    // supplied artwork: only the steel head is in BladeHullPx (the haft is not),
    // and LogHullPx is the silhouette of the upright detailed log (pivot 60,60).
    static readonly Vector2[] BladeHullPx =
    {
        new Vector2(32,90), new Vector2(33,87), new Vector2(35,83), new Vector2(36,82),
        new Vector2(71,50), new Vector2(81,45), new Vector2(99,40), new Vector2(101,41),
        new Vector2(107,45), new Vector2(117,55), new Vector2(118,58), new Vector2(119,62),
        new Vector2(119,66), new Vector2(118,70), new Vector2(86,146), new Vector2(81,147),
        new Vector2(74,145), new Vector2(71,143), new Vector2(67,140), new Vector2(52,126),
        new Vector2(47,121), new Vector2(41,113), new Vector2(37,107), new Vector2(33,99),
        new Vector2(32,94)
    };
    static readonly Vector2[] LogHullPx =
    {
        new Vector2(34,25), new Vector2(37,19), new Vector2(39,17), new Vector2(49,12),
        new Vector2(68,12), new Vector2(74,15), new Vector2(80,21), new Vector2(81,23),
        new Vector2(85,45), new Vector2(85,56), new Vector2(81,96), new Vector2(80,98),
        new Vector2(78,100), new Vector2(72,103), new Vector2(60,107), new Vector2(53,107),
        new Vector2(43,103), new Vector2(41,102), new Vector2(35,96), new Vector2(34,94)
    };

    const float SwingWindup = 0.10f;
    const float SwingStrikeEnd = 0.26f;
    const float SwingDuration = 0.44f;
    const float SwingWindupAngle = -48f; // raises the blade to an upright wind-up
    const float SwingFollowAngle = 62f;  // drives it down through the log
    const float SwingPower = 0.82f;
    const float CooldownAfterSwing = 0.06f;

    SpriteRenderer sr;
    Vector3 restPos;
    Vector3 swingPos;
    Vector2 carryOffset;
    bool held;
    bool swinging;
    bool swingHit;
    float swingElapsed;
    float cooldown;

    void Awake()
    {
        I = this;
    }

    void OnDisable()
    {
        held = false;
        swinging = false;
        Cursor.visible = true;
    }

    public void Init(Vector3 rest)
    {
        restPos = rest;
        transform.position = rest;
        transform.rotation = Quaternion.identity;
        transform.localScale = Vector3.one * GameConfig.AxeScale;
        sr = GetComponent<SpriteRenderer>();
        if (sr == null) sr = gameObject.AddComponent<SpriteRenderer>();
        sr.sprite = Resources.Load<Sprite>("Art/axe");
        sr.sortingOrder = 10;
        Cursor.visible = true;
    }

    void Update()
    {
        if (GameManager.I == null || !GameManager.I.CanPlay)
        {
            if (held || swinging || transform.position != restPos) ResetToRest();
            return;
        }

        if (cooldown > 0f) cooldown -= Time.unscaledDeltaTime * GameManager.I.PlayerSwingSpeed;
        Vector2 mouse = MouseWorld();

        if (!held)
        {
            if (Input.GetMouseButtonDown(0) && IsOverAxe(mouse)) PickUp(mouse);
            return;
        }

        // Right mouse or Esc returns the axe to its place and brings the cursor back.
        if (Input.GetMouseButtonDown(1) || Input.GetKeyDown(KeyCode.Escape))
        {
            PutDown();
            return;
        }

        Cursor.visible = false;

        if (swinging)
        {
            UpdateSwing();
            return;
        }

        if (Input.GetMouseButtonDown(0) && cooldown <= 0f)
        {
            BeginSwing();
            return;
        }

        // Free movement: the cursor is hidden, the axe keeps following its grab point.
        Vector3 target = new Vector3(mouse.x + carryOffset.x, mouse.y + carryOffset.y, 0f);
        transform.position = Vector3.Lerp(transform.position, target, 1f - Mathf.Exp(-34f * Time.unscaledDeltaTime));
        transform.rotation = Quaternion.identity;
    }

    Vector2 MouseWorld()
    {
        var p = Camera.main.ScreenToWorldPoint(Input.mousePosition);
        return new Vector2(p.x, p.y);
    }

    bool IsOverAxe(Vector2 mouse)
    {
        // Opaque bounds of the 256 px axe at rest (rotation 0, 64 ppu).
        Vector2 d = mouse - (Vector2)restPos;
        float s = GameConfig.AxeScale;
        return d.x >= -1.54f * s && d.x <= 1.53f * s && d.y >= -1.40f * s && d.y <= 1.42f * s;
    }

    void PickUp(Vector2 mouse)
    {
        held = true;
        swinging = false;
        swingHit = false;
        cooldown = 0f;
        // Preserve the grabbed point under the (now hidden) cursor: no jump on pickup.
        carryOffset = (Vector2)transform.position - mouse;
        Cursor.visible = false;
        Debug.Log("[Woodland] axe picked up offset=" + carryOffset.ToString("0.###") + " cursorVisible=" + Cursor.visible);
    }

    /// Put the axe back at rest. Safe to call from menus and on phase changes.
    public void PutDown()
    {
        bool wasHeld = held || swinging;
        held = false;
        swinging = false;
        swingHit = false;
        cooldown = 0f;
        transform.position = restPos;
        transform.rotation = Quaternion.identity;
        Cursor.visible = true;
        if (wasHeld) Debug.Log("[Woodland] axe put down cursorVisible=" + Cursor.visible);
    }

    void ResetToRest()
    {
        if (!held && !swinging && transform.position == restPos) return;
        PutDown();
    }

    void BeginSwing()
    {
        swinging = true;
        swingHit = false;
        swingElapsed = 0f;
        swingPos = transform.position;
        Debug.Log("[Woodland] axe swing start pos=" + swingPos.ToString("0.###"));
    }

    float AngleAt(float t)
    {
        if (t <= SwingWindup)
            return Mathf.Lerp(0f, SwingWindupAngle, Mathf.SmoothStep(0f, 1f, t / SwingWindup));
        if (t <= SwingStrikeEnd)
            return Mathf.Lerp(SwingWindupAngle, SwingFollowAngle, Mathf.SmoothStep(0f, 1f, (t - SwingWindup) / (SwingStrikeEnd - SwingWindup)));
        float k = Mathf.Clamp01((t - SwingStrikeEnd) / (SwingDuration - SwingStrikeEnd));
        return Mathf.Lerp(SwingFollowAngle, 0f, Mathf.SmoothStep(0f, 1f, k));
    }

    void UpdateSwing()
    {
        float prevT = swingElapsed;
        swingElapsed += Time.unscaledDeltaTime * GameManager.I.PlayerSwingSpeed;
        float prevAngle = AngleAt(prevT);
        float angle = AngleAt(swingElapsed);
        transform.position = swingPos;
        transform.rotation = Quaternion.Euler(0f, 0f, angle);

        // The blade is only "live" during the descending half of the chop. Sweep
        // the arc in small angle steps so a fast frame cannot tunnel through the log.
        if (!swingHit && prevT < SwingStrikeEnd && swingElapsed > SwingWindup)
        {
            float a = Mathf.Max(prevT, SwingWindup);
            float b = Mathf.Min(swingElapsed, SwingStrikeEnd);
            if (b > a)
            {
                int steps = Mathf.Max(1, Mathf.CeilToInt((b - a) / 0.004f));
                for (int i = 1; i <= steps; i++)
                {
                    float t = Mathf.Lerp(a, b, i / (float)steps);
                    float sample = AngleAt(t);
                    if (BladeTouchesLog(sample))
                    {
                        RegisterHit(sample);
                        break;
                    }
                }
            }
        }

        if (swingElapsed >= SwingDuration)
        {
            if (!swingHit)
            {
                Debug.Log("[Woodland] axe swing finished: miss");
                GameManager.I.OnPlayerMiss();
            }
            swinging = false;
            transform.rotation = Quaternion.identity;
            cooldown = CooldownAfterSwing;
        }
    }

    Vector2[] GetBladeHull(float angle)
    {
        float c = Mathf.Cos(angle * Mathf.Deg2Rad);
        float s = Mathf.Sin(angle * Mathf.Deg2Rad);
        float scale = transform.localScale.x;
        Vector3 p = transform.position;
        var result = new Vector2[BladeHullPx.Length];
        for (int i = 0; i < result.Length; i++)
        {
            Vector2 px = BladeHullPx[i];
            float lx = (px.x - 128f) / ArtPpu * scale;
            float ly = (128f - px.y) / ArtPpu * scale;
            result[i] = new Vector2(p.x + lx * c - ly * s, p.y + lx * s + ly * c);
        }
        return result;
    }

    Vector2[] GetLogHull(LogController log)
    {
        float scale = log.transform.localScale.x;
        Vector3 p = log.transform.position;
        var result = new Vector2[LogHullPx.Length];
        for (int i = 0; i < result.Length; i++)
        {
            Vector2 px = LogHullPx[i];
            result[i] = new Vector2(p.x + (px.x - 60f) / ArtPpu * scale, p.y + (60f - px.y) / ArtPpu * scale);
        }
        return result;
    }

    bool BladeTouchesLog(float angle)
    {
        var gm = GameManager.I;
        if (gm == null) return false;
        var log = gm.CurrentLog;
        if (log == null || !log.IsPlaced) return false;
        return ConvexOverlap(GetBladeHull(angle), GetLogHull(log));
    }

    // Separating Axis Theorem for two convex polygons (CCW/CW both work).
    static bool ConvexOverlap(Vector2[] a, Vector2[] b)
    {
        const float eps = 0.00001f;
        for (int pass = 0; pass < 2; pass++)
        {
            Vector2[] poly = pass == 0 ? a : b;
            for (int i = 0; i < poly.Length; i++)
            {
                Vector2 edge = poly[(i + 1) % poly.Length] - poly[i];
                Vector2 axis = new Vector2(-edge.y, edge.x);
                float minA = float.MaxValue, maxA = float.MinValue;
                float minB = float.MaxValue, maxB = float.MinValue;
                for (int j = 0; j < a.Length; j++) { float d = Vector2.Dot(a[j], axis); minA = Mathf.Min(minA, d); maxA = Mathf.Max(maxA, d); }
                for (int j = 0; j < b.Length; j++) { float d = Vector2.Dot(b[j], axis); minB = Mathf.Min(minB, d); maxB = Mathf.Max(maxB, d); }
                if (maxA < minB - eps || maxB < minA - eps) return false;
            }
        }
        return true;
    }

    void RegisterHit(float angle)
    {
        swingHit = true;
        var gm = GameManager.I;
        var log = gm.CurrentLog;
        if (log == null || !log.IsPlaced) return;

        Vector2[] blade = GetBladeHull(angle);
        Vector2 centre = Vector2.zero;
        for (int i = 0; i < blade.Length; i++) centre += blade[i];
        centre /= blade.Length;

        float aimRange = GameConfig.AimRadius;
        float dx = Mathf.Abs(centre.x - log.transform.position.x);
        bool accurate = dx <= aimRange;
        int hpBefore = log.hp;
        Debug.Log("[Woodland] axe HIT blade at angle=" + angle.ToString("0.0") + " aimDx=" + dx.ToString("0.##")
            + " accurate=" + accurate + " logHp=" + hpBefore);
        gm.ResolveSwing(SwingPower, accurate);
    }
}
