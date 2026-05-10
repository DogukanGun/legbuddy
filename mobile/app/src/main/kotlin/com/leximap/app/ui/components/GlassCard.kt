package com.leximap.app.ui.components

import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import com.leximap.app.ui.theme.GlassBorder
import com.leximap.app.ui.theme.GlassCardShape
import com.leximap.app.ui.theme.GlassOverlay

@Composable
fun GlassCard(
    modifier: Modifier = Modifier,
    content: @Composable BoxScope.() -> Unit,
) {
    Box(
        modifier = modifier
            .clip(GlassCardShape)
            .drawBehind { drawRect(GlassOverlay) }
            .border(1.dp, GlassBorder, GlassCardShape)
            .padding(16.dp),
        content = content,
    )
}
