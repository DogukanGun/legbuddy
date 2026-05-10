package com.leximap.app.ui.components

import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import com.leximap.app.ui.theme.NeuShadowDefault
import com.leximap.app.ui.theme.SurfaceContainerHigh

@Composable
fun StatusNode(
    strokeColor: Color,
    modifier: Modifier = Modifier,
    shadowColor: Color = NeuShadowDefault,
    onClick: (() -> Unit)? = null,
    content: @Composable BoxScope.() -> Unit,
) {
    Box(
        modifier = modifier
            .drawBehind {
                drawRect(shadowColor, topLeft = androidx.compose.ui.geometry.Offset(4.dp.toPx(), 4.dp.toPx()), size = size)
                drawRect(SurfaceContainerHigh)
            }
            .border(2.dp, strokeColor)
            .then(if (onClick != null) Modifier.clickable(onClick = onClick) else Modifier)
            .padding(12.dp),
        content = content,
    )
}
