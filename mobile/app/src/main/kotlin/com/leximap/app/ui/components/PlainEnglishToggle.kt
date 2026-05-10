package com.leximap.app.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.leximap.app.ui.theme.OnSurface
import com.leximap.app.ui.theme.OnSurfaceVariant
import com.leximap.app.ui.theme.Outline
import com.leximap.app.ui.theme.Secondary
import com.leximap.app.ui.theme.SecondaryContainer
import com.leximap.app.ui.theme.SurfaceContainerHigh

@Composable
fun PlainEnglishToggle(enabled: Boolean, onToggle: (Boolean) -> Unit, modifier: Modifier = Modifier) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = modifier
            .border(1.dp, Outline)
            .background(SurfaceContainerHigh)
            .clickable { onToggle(!enabled) }
            .padding(horizontal = 12.dp, vertical = 6.dp),
    ) {
        Text(
            text = "LEGAL",
            style = MaterialTheme.typography.labelSmall,
            color = if (!enabled) OnSurface else OnSurfaceVariant,
        )
        Box(
            modifier = Modifier
                .padding(horizontal = 8.dp)
                .width(36.dp)
                .background(if (enabled) SecondaryContainer else SurfaceContainerHigh)
                .border(1.dp, Secondary)
                .padding(2.dp),
        )
        Text(
            text = "PLAIN",
            style = MaterialTheme.typography.labelSmall,
            color = if (enabled) Secondary else OnSurfaceVariant,
        )
    }
}
