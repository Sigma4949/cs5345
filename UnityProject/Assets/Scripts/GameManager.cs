using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class GameManager : MonoBehaviour
{
    public List<BotAI> bots = new List<BotAI>();
    public PlayerController player;
    public Text hudScore, hudBottom, hudCenter;
    public int scoreCT, scoreT, round = 1, money = 800;
    public float timeLeft = 115f;

    // --- C4: установка на A-пленте (точка -36,-36), взрыв через 40 сек = победа ---
    public Vector3 plantZone = new Vector3(-36, 1, -36);
    public bool bombPlanted; public float bombTimer, plantProgress; float beepAcc;
    public void PlantBomb()
    {
        if (bombPlanted) return;
        bombPlanted = true; bombTimer = 40f; SoundManager.Plant();
        if (hudCenter) hudCenter.text = "БОМБА УСТАНОВЛЕНА! Защищай её 40 сек";
    }
    void UpdateBomb()
    {
        if (!bombPlanted) return;
        bombTimer -= Time.deltaTime; beepAcc += Time.deltaTime;
        if (beepAcc > Mathf.Max(0.25f, bombTimer / 12f)) { beepAcc = 0; SoundManager.BeepTick(); }
        if (bombTimer <= 0)
        {
            bombPlanted = false; SoundManager.Explosion(); scoreCT++;
            EndRound("ВЗРЫВ! Бомба сработала +$1400"); money += 1400;
        }
    }

    void Update()
    {
        timeLeft -= Time.deltaTime; UpdateBomb();
        if (timeLeft <= 0) { scoreT++; EndRound("ВРЕМЯ ВЫШЛО — раунд за T"); }
        if (hudScore) hudScore.text = $"CT {scoreCT} : {scoreT} T   •   {Mathf.CeilToInt(timeLeft) / 60}:{(Mathf.CeilToInt(timeLeft) % 60):00}   •   Раунд {round}   •   ${money}";
    }

    public void OnBotKilled(BotAI bot)
    {
        money += 300;
        if (bots.TrueForAll(b => !b.alive)) { scoreCT++; EndRound("РАУНД ВЫИГРАН! +$1400"); money += 1400; }
    }

    public void OnPlayerKilled() { scoreT++; EndRound("ВЫ ПОГИБЛИ — раунд за T"); }

    void EndRound(string msg)
    {
        if (hudCenter) hudCenter.text = msg;
        CancelInvoke(); Invoke(nameof(ResetRound), 3f);
    }

    void ResetRound()
    {
        round++; timeLeft = 115f; bombPlanted = false; plantProgress = 0;
        if (hudCenter) hudCenter.text = "";
        player.ResetPlayer(new Vector3(48, 1.2f, 48));
        foreach (var b in bots) b.Respawn();
    }
}
