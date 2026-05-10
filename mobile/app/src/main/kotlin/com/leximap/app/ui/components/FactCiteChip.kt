package com.leximap.app.ui.components

import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.leximap.app.ui.theme.OutlineVariant
import com.leximap.app.ui.theme.Secondary

@Composable
fun FactCiteChip(label: String, onClick: () -> Unit = {}, modifier: Modifier = Modifier) {
    Text(
        text = label,
        style = MaterialTheme.typography.labelLarge,
        color = Secondary,
        modifier = modifier
            .border(1.dp, OutlineVariant)
            .clickable(onClick = onClick)
            .padding(horizontal = 8.dp, vertical = 4.dp),
    )
}
