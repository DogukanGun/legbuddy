package com.leximap.app.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import com.leximap.app.domain.model.RiskLevel
import com.leximap.app.ui.theme.ErrorContainer
import com.leximap.app.ui.theme.OnErrorContainer
import com.leximap.app.ui.theme.RiskHigh
import com.leximap.app.ui.theme.RiskLow
import com.leximap.app.ui.theme.RiskMedium
import com.leximap.app.ui.theme.TertiaryContainer

@Composable
fun RiskBadge(level: RiskLevel, modifier: Modifier = Modifier) {
    val (bg, fg, label) = when (level) {
        RiskLevel.LOW    -> Triple(TertiaryContainer, RiskLow, "LOW")
        RiskLevel.MEDIUM -> Triple(Color(0xFF3D2800), RiskMedium, "MEDIUM")
        RiskLevel.HIGH   -> Triple(ErrorContainer, RiskHigh, "HIGH")
    }
    Text(
        text = label,
        style = MaterialTheme.typography.labelSmall,
        color = fg,
        modifier = modifier
            .clip(RoundedCornerShape(2.dp))
            .background(bg)
            .border(1.dp, fg.copy(alpha = 0.4f), RoundedCornerShape(2.dp))
            .padding(horizontal = 6.dp, vertical = 2.dp),
    )
}
