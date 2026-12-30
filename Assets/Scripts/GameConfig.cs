using UnityEngine;

public static class GameConfig
{
    public const int RefWidth = 480;
    public const int RefHeight = 270;
    public const int PPU = 32;

    // Detailed gameplay art uses the background's 64 px/world pixel grid.
    public const float StumpX = 0f;
    // build26: slightly larger than build25 (+20% linear) and lowered another
    // 0.452 world (about half of build25's lowering step). The roots now rest
    // on the same ground line as fallen logs.
    public const float GroundY = -3.90f;
    public const float StumpScale = 0.6f;
    public const float StumpBottomOffset = 1.546875f * StumpScale; // visible roots at this scale
    public const float StumpCenterY = GroundY + StumpBottomOffset;  // -2.971875
    public const float StumpCrownY = StumpCenterY + 1.20f * StumpScale; // centre of the cut face
    public const float StumpTopY = StumpCrownY;

    public const float LogLyingScale = 0.575f;
    public const float LogStandScale = 0.675f;
    public const float LogStandHalfHeight = 0.75f * LogStandScale;    // visible upright half-height
    public const float LogLyingHalfHeight = 26f / 64f * LogLyingScale; // visible lying half-height
    public const float LogPlacedY = StumpTopY + LogStandHalfHeight;   // -1.745625
    // Dropped logs rest on the visible meadow just above the bottom HUD strip,
    // so a missed log stays fully visible and clickable instead of vanishing
    // behind the buttons. Its bottom pixel lands at screen row ~488.
    public const float LogGroundCenterY = -3.17f;
    public const float LogFallGravity = 18f;
    public const float LogLandingTilt = 14f;

    // Letting go while the lying log actually overlaps the stump crown seats it.
    // The target is the crown itself (not the old upright-log centre above it).
    public static readonly Vector2 LogDropTarget = new Vector2(StumpX + 0.02f, StumpCrownY);
    public const float LogDropRadius = 0.70f;

    public const float WoodpileScale = 1.5f;
    public static readonly Vector3 WoodpilePos = new Vector3(-5.42f, -2.12f, 0f);
    // Every visible pixel of the enlarged pile above/beside the bottom HUD is a
    // grab point. The rectangle matches its 110..475 x 301..488 screen bounds.
    public static readonly Rect WoodpilePickArea = new Rect(-8.30f, -3.41f, 5.75f, 2.93f);
    // Origin used only while hidden; the log is never rendered lying on the pile.
    public static readonly Vector3 LogHiddenPos = new Vector3(-4.96f, -0.48f, 0f);

    public static readonly Vector3 AxeRestPos = new Vector3(3.45f, -2.55f, 0f);
    public const float AxeScale = 0.85f; // build26: about 15% smaller, same grip/rest point

    public const float DragPickupRadius = 0.85f; // click a fallen log on the ground to retry
    public const float AimRadius = 0.75f;
}
