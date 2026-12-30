using UnityEngine;

public class LogController : MonoBehaviour
{
    public enum State { Hidden, Dragging, Placed, Falling, Grounded, Split }
    public State state { get; private set; }

    public int GradeIndex { get; private set; }
    public int hp;
    public int maxHp;

    SpriteRenderer sr;
    Vector3 homePos;
    Vector3 placedPos;
    Vector3 dragOffset;
    bool dragging;
    bool falling;
    float fallVelocityY;
    float fallStartY;
    float fallTilt;

    Sprite sprLying, sprStand, sprCrack1, sprCrack2, sprHalfL, sprHalfR;

    public bool IsPlaced => state == State.Placed;
    public bool IsGrounded => state == State.Grounded;
    public bool IsFalling => state == State.Falling;

    void Awake()
    {
        sr = GetComponent<SpriteRenderer>();
        if (sr == null) sr = gameObject.AddComponent<SpriteRenderer>();
        sr.sortingOrder = 5;
        sprLying = R("log_whole");
        sprStand = R("log_stand");
        sprCrack1 = R("log_stand_crack1");
        sprCrack2 = R("log_stand_crack2");
        sprHalfL = R("log_half_left");
        sprHalfR = R("log_half_right");
    }

    Sprite R(string n) => Resources.Load<Sprite>("Art/" + n);

    public void Init(Vector3 home, Vector3 placed, int gradeIndex)
    {
        homePos = home;
        placedPos = placed;
        GradeIndex = Mathf.Clamp(gradeIndex, 0, GameContent.Logs.Length - 1);
        maxHp = GameContent.Logs[GradeIndex].Hp;
        hp = maxHp;
        dragging = false;
        falling = false;
        state = State.Hidden;
        transform.position = home;
        transform.localScale = Vector3.one * GameConfig.LogLyingScale;
        transform.rotation = Quaternion.identity;
        sr.sprite = sprLying;
        sr.sortingOrder = 5;
        sr.enabled = false; // never shown on the pile until the player clicks it
        foreach (var c in GetComponentsInChildren<Collider2D>()) Destroy(c);
    }

    // A log that already fell to the ground can be picked up again by clicking it.
    public bool CanGrab(Vector3 p) =>
        state == State.Grounded &&
        Vector2.Distance(p, transform.position) < GameConfig.DragPickupRadius;

    // A hidden log can be taken by clicking anywhere on the pile's visible bounds.
    public bool CanPullFromPile(Vector3 p) =>
        state == State.Hidden &&
        GameConfig.WoodpilePickArea.Contains(new Vector2(p.x, p.y));

    public bool BeginPull(Vector3 mouseWorld)
    {
        if (state != State.Hidden) return false;

        dragging = true;
        falling = false;
        state = State.Dragging;
        // Immediate: the log is created under the cursor on the very click frame,
        // with no upward slide and no click-point offset.
        transform.position = new Vector3(mouseWorld.x, mouseWorld.y, 0f);
        transform.localScale = Vector3.one * GameConfig.LogLyingScale;
        transform.rotation = Quaternion.identity;
        sr.sprite = sprLying;
        sr.sortingOrder = 5; // in front of the pile while held
        sr.enabled = true;
        dragOffset = Vector3.zero;
        Debug.Log("[Woodland] log taken from pile at cursor=" + transform.position.ToString("0.###")
            + "; immediate=True; hiddenBefore=True");
        return true;
    }

    // Pick up a log that landed on the ground (retry), without returning it to the pile.
    public void BeginDrag(Vector3 mouseWorld)
    {
        if (state != State.Grounded) return;
        dragging = true;
        falling = false;
        state = State.Dragging;
        sr.enabled = true;
        sr.sortingOrder = 5;
        sr.sprite = sprLying;
        transform.rotation = Quaternion.identity;
        dragOffset = transform.position - new Vector3(mouseWorld.x, mouseWorld.y, 0f);
        dragOffset.z = 0f;
        Debug.Log("[Woodland] grounded log picked up again at " + transform.position.ToString("0.###"));
    }

    public void Drag(Vector3 mouseWorld)
    {
        if (!dragging) return;
        Vector3 p = mouseWorld + dragOffset;
        p.z = 0f;
        transform.position = p;
    }

    public void EndDrag(Vector3 mouseWorld)
    {
        if (!dragging) return;
        dragging = false;
        float distance = Vector2.Distance(transform.position, GameConfig.LogDropTarget);
        if (distance <= GameConfig.LogDropRadius)
        {
            Debug.Log("[Woodland] log dropped ON stump at " + transform.position.ToString("0.###")
                + " distance=" + distance.ToString("0.##"));
            PlaceOnStump();
        }
        else
        {
            Debug.Log("[Woodland] log dropped OFF stump at " + transform.position.ToString("0.###")
                + " distance=" + distance.ToString("0.##") + "; willFall=True; canReturnToPile=False");
            DropToGround();
        }
        if (GameManager.I != null) GameManager.I.SaveProgress();
    }

    public void PlaceOnStump()
    {
        if (state != State.Hidden && state != State.Dragging) return;
        state = State.Placed;
        dragging = false;
        falling = false;
        transform.position = placedPos;
        transform.localScale = Vector3.one * GameConfig.LogStandScale;
        transform.rotation = Quaternion.identity;
        sr.enabled = true;
        sr.sortingOrder = 5;
        sr.sprite = sprStand;
    }

    void DropToGround()
    {
        falling = true;
        state = State.Falling;
        fallVelocityY = 0f;
        fallStartY = transform.position.y;
        fallTilt = Random.Range(-GameConfig.LogLandingTilt, GameConfig.LogLandingTilt);
        if (fallStartY <= GameConfig.LogGroundCenterY)
        {
            LandOnGround();
        }
    }

    void Update()
    {
        if (!falling || state != State.Falling) return;
        float dt = Time.deltaTime;
        fallVelocityY -= GameConfig.LogFallGravity * dt;
        float newY = transform.position.y + fallVelocityY * dt;
        float ground = GameConfig.LogGroundCenterY;
        if (newY <= ground)
        {
            transform.position = new Vector3(transform.position.x, ground, 0f);
            transform.rotation = Quaternion.Euler(0f, 0f, fallTilt);
            LandOnGround();
        }
        else
        {
            float k = Mathf.InverseLerp(fallStartY, ground, newY);
            transform.position = new Vector3(transform.position.x, newY, 0f);
            transform.rotation = Quaternion.Euler(0f, 0f, Mathf.Lerp(0f, fallTilt, Mathf.SmoothStep(0f, 1f, k)));
        }
    }

    void LandOnGround()
    {
        falling = false;
        state = State.Grounded;
        transform.position = new Vector3(transform.position.x, GameConfig.LogGroundCenterY, 0f);
        transform.rotation = Quaternion.Euler(0f, 0f, fallTilt);
        Debug.Log("[Woodland] log landed on ground at " + transform.position.ToString("0.###")
            + "; state=Grounded; canGrab=True; returnToPile=False");
    }

    public bool ApplyDamage(float damage)
    {
        if (state != State.Placed) return false;
        int dmg = Mathf.Max(1, Mathf.RoundToInt(damage));
        hp -= dmg;
        if (hp <= 0) { Split(); return true; }
        float frac = hp / (float)Mathf.Max(1, maxHp);
        sr.sprite = frac <= 0.33f ? sprCrack2 : (frac < 0.99f ? sprCrack1 : sprStand);
        return false;
    }

    public bool ForceSplit()
    {
        if (state != State.Placed) return false;
        hp = 0;
        Split();
        return true;
    }

    void Split()
    {
        state = State.Split;
        dragging = false;
        falling = false;
        sr.enabled = false;
        SpawnHalf(true);
        SpawnHalf(false);
        SpawnChips();
        if (AudioManager.I != null) { AudioManager.I.Crack(); AudioManager.I.Fall(); }
        GameManager.I.OnLogSplit(this);
    }

    void SpawnHalf(bool left)
    {
        var go = new GameObject(left ? "HalfL" : "HalfR");
        go.transform.position = transform.position + new Vector3(left ? -0.22f : 0.22f, 0.12f, 0f);
        var r = go.AddComponent<SpriteRenderer>();
        r.sprite = left ? sprHalfL : sprHalfR;
        r.transform.localScale = Vector3.one * GameConfig.LogStandScale;
        r.sortingOrder = 6;
        var rb = go.AddComponent<Rigidbody2D>();
        go.AddComponent<BoxCollider2D>();
        rb.AddForce(new Vector2(left ? -3f : 3f, 3.5f), ForceMode2D.Impulse);
        rb.AddTorque(left ? 2f : -2f);
        Destroy(go, 2f);
    }

    void SpawnChips()
    {
        var chip = Resources.Load<Sprite>("Art/wood_chip");
        for (int i = 0; i < 7; i++)
        {
            var go = new GameObject("Chip");
            go.transform.position = transform.position + new Vector3(Random.Range(-0.18f, 0.18f), 0.18f, 0f);
            var r = go.AddComponent<SpriteRenderer>();
            r.sprite = chip;
            r.sortingOrder = 7;
            var rb = go.AddComponent<Rigidbody2D>();
            go.AddComponent<BoxCollider2D>();
            rb.AddForce(new Vector2(Random.Range(-4f, 4f), Random.Range(2f, 5f)), ForceMode2D.Impulse);
            rb.AddTorque(Random.Range(-6f, 6f));
            Destroy(go, 1.5f);
        }
    }
}
