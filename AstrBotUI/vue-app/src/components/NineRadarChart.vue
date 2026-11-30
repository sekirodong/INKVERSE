<template>
  <div class="radar-chart-wrapper">
    <Radar :data="chartData" :options="chartOptions" />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Radar } from 'vue-chartjs'
import {
  Chart as ChartJS,
  RadialLinearScale,
  PointElement,
  LineElement,
  Filler,
  Tooltip,
  Legend
} from 'chart.js'

ChartJS.register(RadialLinearScale, PointElement, LineElement, Filler, Tooltip, Legend)

interface Props {
  gridCounts: Record<number, number>
  primaryColor?: string
  secondaryColor?: string
}

const props = withDefaults(defineProps<Props>(), {
  primaryColor: '#F59E0B',
  secondaryColor: '#8B5CF6'
})

// Six dimensional energy mapping based on Lo Shu planes
const dimensions = computed(() => {
  const c = props.gridCounts
  return {
    labels: ['心智力', '情感力', '务实力', '思想力', '意志力', '行动力'],
    // Mental Plane: 4-9-2, Emotional: 3-5-7, Practical: 8-1-6
    // Thought: 4-3-8, Will: 9-5-1, Action: 2-7-6
    values: [
      Math.min(((c[4] || 0) + (c[9] || 0) + (c[2] || 0)) * 25, 100), // Mental
      Math.min(((c[3] || 0) + (c[5] || 0) + (c[7] || 0)) * 25, 100), // Emotional
      Math.min(((c[8] || 0) + (c[1] || 0) + (c[6] || 0)) * 25, 100), // Practical
      Math.min(((c[4] || 0) + (c[3] || 0) + (c[8] || 0)) * 25, 100), // Thought
      Math.min(((c[9] || 0) + (c[5] || 0) + (c[1] || 0)) * 25, 100), // Will
      Math.min(((c[2] || 0) + (c[7] || 0) + (c[6] || 0)) * 25, 100), // Action
    ]
  }
})

const chartData = computed(() => ({
  labels: dimensions.value.labels,
  datasets: [
    {
      label: '能量分布',
      data: dimensions.value.values,
      backgroundColor: hexToRgba(props.primaryColor, 0.2),
      borderColor: props.primaryColor,
      borderWidth: 2,
      pointBackgroundColor: props.primaryColor,
      pointBorderColor: '#fff',
      pointBorderWidth: 2,
      pointRadius: 5,
      pointHoverRadius: 7,
      fill: true
    }
  ]
}))

const chartOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: true,
  plugins: {
    legend: { display: false },
    tooltip: {
      backgroundColor: 'rgba(0,0,0,0.75)',
      titleFont: { size: 13, family: 'Nunito' },
      bodyFont: { size: 12, family: 'Nunito' },
      padding: 10,
      cornerRadius: 8,
      callbacks: {
        label: (ctx: any) => `${ctx.label}: ${ctx.raw}%`
      }
    }
  },
  scales: {
    r: {
      beginAtZero: true,
      max: 100,
      ticks: {
        stepSize: 25,
        display: false
      },
      grid: {
        color: 'rgba(0,0,0,0.06)',
        circular: true
      },
      angleLines: {
        color: 'rgba(0,0,0,0.08)'
      },
      pointLabels: {
        font: { size: 12, family: 'Nunito', weight: '600' as const },
        color: '#636E72',
        padding: 8
      }
    }
  },
  animation: {
    duration: 1200,
    easing: 'easeOutQuart' as const
  }
}))

function hexToRgba(hex: string, alpha: number): string {
  const r = parseInt(hex.slice(1, 3), 16)
  const g = parseInt(hex.slice(3, 5), 16)
  const b = parseInt(hex.slice(5, 7), 16)
  return `rgba(${r}, ${g}, ${b}, ${alpha})`
}
</script>

<style scoped>
.radar-chart-wrapper {
  width: 100%;
  max-width: 320px;
  margin: 0 auto;
  padding: 0.5rem;
}
</style>
