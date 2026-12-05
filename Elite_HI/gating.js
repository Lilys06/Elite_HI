// gating.js — client-side tier gating for the Elite HI prototype.
// Makes the check_gating() logic from elite_hi.py visible in the UI:
// a tier's cards stay locked until every competency in the
// prerequisite tier reaches 100%. Prototype-level gate

const TIER_REQUIREMENTS = {
  core: ["clinical_informatics", "health_standards"],
  applied: ["data_mining", "process_development"],
  advanced: ["ai_prompting", "develop_an_app"]
};

const TIER_NAMES = {
  core: "Core",
  applied: "Applied",
  advanced: "Advanced"
};

function isTierComplete(tier, progress) {
  const keys = TIER_REQUIREMENTS[tier];
  if (!keys || !progress || !progress.per_competency) return false;
  return keys.every(function (key) {
    const comp = progress.per_competency[key];
    return comp !== undefined && comp.percent === 100;
  });
}

// applyTierGate("core", "applied") locks every element with
// data-tier="applied" until both Core competencies show 100%.
// Runs once on page load. Missing progress data counts as locked,
// so a failed progress.js load never leaves a tier open.

function applyTierGate(prerequisiteTier, cardTier) {
  const unlocked = isTierComplete(prerequisiteTier, window.ELITE_HI_PROGRESS);
    document.querySelectorAll('[data-tier="' + cardTier + '"]').forEach(function (card) {
    const host = card.querySelector(".comp-card") || card;
        if (unlocked) {
      card.classList.remove("tier-locked");
      const lock = host.querySelector(".lock-indicator");
      if (lock) lock.remove();
      return;
    }

    card.classList.add("tier-locked");
    if (!host.querySelector(".lock-indicator")) {
      const lock = document.createElement("div");
      lock.className = "lock-indicator";
      lock.textContent = "Locked — complete the " + TIER_NAMES[prerequisiteTier] + " tier to unlock";
      host.appendChild(lock);
    }

    card.querySelectorAll("a").forEach(function (link) {
      link.setAttribute("aria-disabled", "true");
      link.tabIndex = -1;
    });
  });
}
