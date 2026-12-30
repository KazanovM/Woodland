using UnityEngine;

/// Day -> warm dusk -> pink sunset -> twilight with one twinkling star.
/// Progress follows the shift: logs 0..10 map to 0..1. The visual value is eased
/// so each chopped log starts a short, gentle darkening rather than a hard cut.
/// Drawn in OnGUI above the rendered world but below the HUD, so the UI stays readable.
public partial class GameManager
{
    // Sunset polish is postponed to a separate request (build25). Keep the whole
    // visual/mechanic available behind this switch; false means no tint, star,
    // sunset pause or "Закат опускается..." toast. Shifts still rotate normally.
    const bool SunsetEnabled = false;

    Texture2D sunsetGrad;
    Texture2D starTex;
    float dayVisual;
    float dayTarget;

    void InitDayNight()
    {
        if (!SunsetEnabled)
        {
            dayVisual = 0f;
            dayTarget = 0f;
            Debug.Log("[Woodland] daynight sunset disabled (build25)");
            return;
        }
        sunsetGrad = Resources.Load<Texture2D>("UI/ui_sunset_grad");
        starTex = Resources.Load<Texture2D>("UI/ui_star");
        Debug.Log("[Woodland] daynight grad=" + (sunsetGrad != null) + " star=" + (starTex != null));
    }

    void UpdateDayNight()
    {
        if (!SunsetEnabled)
        {
            dayVisual = 0f;
            dayTarget = 0f;
            return;
        }
        if (phase == Phase.Playing)
        {
            dayTarget = ShiftProgress01;
            // 3.5 s full-range speed: catching up one log (0.1) takes ~0.35 s.
            dayVisual = Mathf.MoveTowards(dayVisual, dayTarget, Time.unscaledDeltaTime / 3.5f);
        }
        else
        {
            dayTarget = 0f;
            dayVisual = Mathf.MoveTowards(dayVisual, 0f, Time.unscaledDeltaTime / 1.5f);
        }
    }

    // Called when the phase switches to Playing (Continue/New game/next shift).
    void SnapDayToShift()
    {
        if (!SunsetEnabled)
        {
            dayVisual = 0f;
            dayTarget = 0f;
            return;
        }
        dayTarget = ShiftProgress01;
        dayVisual = dayTarget;
    }

    void DrawDayNightOverlay()
    {
        if (!SunsetEnabled) return;
        float p = dayVisual;
        if (p <= 0.0005f) return;

        // 1) darken the whole scene with a deep violet evening tint
        float dark = 0.60f * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.15f, 1f, p));
        Color old = GUI.color;
        if (dark > 0.0005f)
        {
            GUI.color = new Color(18f / 255f, 16f / 255f, 48f / 255f, dark);
            GUI.DrawTexture(new Rect(0f, 0f, uiW, uiH), Texture2D.whiteTexture);
        }

        // 2) warm sunset washes over the sky and falls off below the horizon
        float warm = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.25f, 0.97f, p));
        if (warm > 0.0005f && sunsetGrad != null)
        {
            GUI.color = new Color(1f, 1f, 1f, warm);
            GUI.DrawTexture(new Rect(0f, 0f, uiW, uiH), sunsetGrad, ScaleMode.StretchToFill, true);
        }
        GUI.color = old;

        // 3) one star: appears late in the shift and twinkles above the sunset
        DrawEveningStar(p);
    }

    void DrawEveningStar(float p)
    {
        if (starTex == null) return;
        float appear = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.70f, 0.94f, p));
        if (appear <= 0.002f) return;
        float t = Time.unscaledTime;
        float pulse = 0.5f + 0.5f * Mathf.Sin(t * 4.3f + Mathf.Sin(t * 1.73f) * 1.65f);
        // Clear blue-sky patch at HD artwork position (648,72): to the right of the
        // HP plaque, left of the hint panel and above the toast strip.
        float cx = uiW * 0.5f + 168f;
        float cy = 72f;
        float size = 24f * appear * (0.78f + 0.28f * pulse);
        float alpha = appear * (0.68f + 0.32f * pulse);
        var oldColor = GUI.color;
        // broad, faint halo first, then the crisp four-point star itself
        GUI.color = new Color(1f, 0.90f, 0.66f, alpha * 0.22f);
        float gs = size * 1.95f;
        GUI.DrawTexture(new Rect(cx - gs * 0.5f, cy - gs * 0.5f, gs, gs), starTex, ScaleMode.StretchToFill, true);
        GUI.color = new Color(1f, 1f, 1f, alpha);
        GUI.DrawTexture(new Rect(cx - size * 0.5f, cy - size * 0.5f, size, size), starTex, ScaleMode.StretchToFill, true);
        GUI.color = oldColor;
    }

    void DrawAmbientSpeech()
    {
        if (ambient == null || !ambient.speechVisible) return;
        float vx = uiW * 0.5f + ambient.speechWorld.x * 64f;
        float vy = uiH * 0.5f - ambient.speechWorld.y * 64f;
        const float w = 252f, h = 36f;
        var r = new Rect(Mathf.Clamp(vx - w * 0.5f, 8f, uiW - w - 8f), vy - h - 5f, w, h);
        GUI.Label(r, ambient.speechText, stToast);
    }
}
