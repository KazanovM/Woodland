using System;
using UnityEngine;

/// Runs on the dedicated music child object and applies the boost that an
/// AudioSource.volume (clamped to 0..1) cannot provide. Quiet tracks are
/// amplified linearly; only peaks above the knee are smoothly limited so the
/// final integer audio output never clips hard.
public class MusicGainFilter : MonoBehaviour
{
    public float gain = 0.90f;

    void OnAudioFilterRead(float[] data, int channels)
    {
        float g = gain;
        if (g <= 0.0001f)
        {
            Array.Clear(data, 0, data.Length);
            return;
        }
        if (g <= 1f)
        {
            for (int i = 0; i < data.Length; i++) data[i] *= g;
            return;
        }

        const float knee = 0.95f;
        const float headroom = 1f - knee;
        for (int i = 0; i < data.Length; i++)
        {
            float x = data[i] * g;
            if (x > knee)
                x = knee + headroom * (float)Math.Tanh((x - knee) / headroom);
            else if (x < -knee)
                x = -knee - headroom * (float)Math.Tanh((-x - knee) / headroom);
            data[i] = x;
        }
    }
}
