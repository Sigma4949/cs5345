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

    void Update()
    {
        timeLeft -= Time.deltaTime;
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
        round++; timeLeft = 115f;
        if (hudCenter) hudCenter.text = "";
        player.ResetPlayer(new Vector3(48, 1.2f, 48));
        foreach (var b in bots) b.Respawn();
    }
}
