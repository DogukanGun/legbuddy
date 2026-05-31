package com.leximap.app.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.unit.dp
import com.leximap.app.ui.theme.ChipShape
import com.leximap.app.ui.theme.Secondary

@Composable
fun FactCiteChip(label: String, onClick: () -> Unit = {}, modifier: Modifier = Modifier) {
    Text(
        text = label,
        style = MaterialTheme.typography.labelLarge,
        color = Secondary,
        modifier = modifier
            .clip(ChipShape)
            .background(Secondary.copy(alpha = 0.15f))
            .border(1.dp, Secondary.copy(alpha = 0.4f), ChipShape)
            .clickable(onClick = onClick)
            .padding(horizontal = 12.dp, vertical = 8.dp),
    )
}
