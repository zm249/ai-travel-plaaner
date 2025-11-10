<template>
  <div class="voice-input">
    <button
      type="button"
      @click="toggleRecording"
      :class="['voice-btn', { 'recording': isRecording, 'disabled': !isSupported }]"
      :disabled="!isSupported"
      :title="isSupported ? (isRecording ? '停止录音' : '开始语音输入') : '浏览器不支持语音输入'"
    >
      <span v-if="isRecording" class="recording-indicator">●</span>
      <span class="voice-icon">{{ isRecording ? '⏹' : '🎤' }}</span>
      <span class="voice-text">{{ isRecording ? '录音中...' : '语音输入' }}</span>
    </button>
    <div v-if="error" class="error-message">{{ error }}</div>
    <div v-if="isSupported && !isRecording && transcript" class="transcript-preview">
      <span class="transcript-label">识别结果：</span>
      <span class="transcript-text">{{ transcript }}</span>
    </div>
  </div>
</template>

<script>
export default {
  name: 'VoiceInput',
  props: {
    modelValue: {
      type: String,
      default: ''
    }
  },
  emits: ['update:modelValue', 'transcript'],
  data() {
    return {
      isRecording: false,
      isSupported: false,
      recognition: null,
      transcript: '',
      error: null,
      finalTranscript: ''
    };
  },
  mounted() {
    this.initSpeechRecognition();
  },
  beforeUnmount() {
    this.stopRecording();
  },
  methods: {
    initSpeechRecognition() {
      // 检查浏览器支持
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      
      if (!SpeechRecognition) {
        this.isSupported = false;
        this.error = '您的浏览器不支持语音识别功能。请使用 Chrome、Edge 或 Safari 浏览器。';
        return;
      }

      this.isSupported = true;
      this.recognition = new SpeechRecognition();
      
      // 配置识别选项
      this.recognition.continuous = true; // 持续识别
      this.recognition.interimResults = true; // 返回临时结果
      this.recognition.lang = 'zh-CN'; // 设置为中文

      // 识别开始事件
      this.recognition.onstart = () => {
        this.isRecording = true;
        this.error = null;
        this.transcript = '';
        this.finalTranscript = '';
      };

      // 识别结果事件
      this.recognition.onresult = (event) => {
        let interimTranscript = '';
        let newFinalTranscript = '';

        for (let i = event.resultIndex; i < event.results.length; i++) {
          const transcript = event.results[i][0].transcript;
          if (event.results[i].isFinal) {
            newFinalTranscript += transcript + ' ';
          } else {
            interimTranscript += transcript;
          }
        }

        // 更新最终识别结果（累积）
        if (newFinalTranscript) {
          this.finalTranscript += newFinalTranscript;
        }
        
        // 显示完整识别结果（最终结果 + 临时结果）
        this.transcript = this.finalTranscript.trim() + (interimTranscript ? ' ' + interimTranscript : '');
      };

      // 识别结束事件
      this.recognition.onend = () => {
        this.isRecording = false;
        // 如果有最终识别结果，更新到父组件
        if (this.finalTranscript.trim()) {
          // 将识别结果追加到现有文本后面
          const trimmedTranscript = this.finalTranscript.trim();
          const currentValue = this.modelValue || '';
          const newValue = currentValue 
            ? currentValue + (currentValue.endsWith(' ') ? '' : ' ') + trimmedTranscript
            : trimmedTranscript;
          
          this.$emit('update:modelValue', newValue);
          this.$emit('transcript', trimmedTranscript);
          
          // 清空识别结果，为下次录音做准备
          this.finalTranscript = '';
          this.transcript = '';
        } else {
          // 没有识别结果，清空临时显示
          this.transcript = '';
        }
      };

      // 识别错误事件
      this.recognition.onerror = (event) => {
        this.isRecording = false;
        let errorMessage = '语音识别出错：';
        
        switch (event.error) {
          case 'no-speech':
            errorMessage = '未检测到语音，请重试';
            break;
          case 'audio-capture':
            errorMessage = '无法访问麦克风，请检查权限设置';
            break;
          case 'not-allowed':
            errorMessage = '麦克风访问被拒绝，请在浏览器设置中允许访问';
            break;
          case 'network':
            errorMessage = '网络错误，请检查网络连接';
            break;
          case 'aborted':
            errorMessage = '语音识别已中止';
            break;
          default:
            errorMessage = `语音识别出错：${event.error}`;
        }
        
        this.error = errorMessage;
        console.error('Speech recognition error:', event.error);
      };

      // 识别无法开始事件
      this.recognition.onnomatch = () => {
        this.error = '无法识别语音，请重试';
      };
    },
    toggleRecording() {
      if (!this.isSupported) {
        return;
      }

      if (this.isRecording) {
        this.stopRecording();
      } else {
        this.startRecording();
      }
    },
    startRecording() {
      if (!this.recognition) {
        this.error = '语音识别未初始化';
        return;
      }

      try {
        this.error = null;
        this.transcript = '';
        this.finalTranscript = '';
        this.recognition.start();
      } catch (error) {
        console.error('Failed to start recognition:', error);
        this.error = '启动语音识别失败，请重试';
        this.isRecording = false;
      }
    },
    stopRecording() {
      if (this.recognition && this.isRecording) {
        try {
          this.recognition.stop();
        } catch (error) {
          console.error('Failed to stop recognition:', error);
        }
      }
      this.isRecording = false;
    },
    clearTranscript() {
      this.transcript = '';
      this.finalTranscript = '';
      this.error = null;
    }
  }
};
</script>

<style scoped>
.voice-input {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.voice-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  background-color: #42b983;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.3s;
}

.voice-btn:hover:not(.disabled) {
  background-color: #36a476;
}

.voice-btn.recording {
  background-color: #dc3545;
  animation: pulse 1.5s infinite;
}

.voice-btn.recording:hover {
  background-color: #c82333;
}

.voice-btn.disabled {
  background-color: #ccc;
  cursor: not-allowed;
  opacity: 0.6;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.7;
  }
}

.recording-indicator {
  color: #fff;
  font-size: 1rem;
  animation: blink 1s infinite;
}

@keyframes blink {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.3;
  }
}

.voice-icon {
  font-size: 1.2rem;
}

.voice-text {
  font-weight: 500;
}

.error-message {
  padding: 0.5rem;
  background-color: #fee;
  color: #c33;
  border-radius: 4px;
  font-size: 0.85rem;
  text-align: left;
}

.transcript-preview {
  padding: 0.5rem;
  background-color: #f0f9ff;
  border: 1px solid #b3d9ff;
  border-radius: 4px;
  font-size: 0.85rem;
  text-align: left;
}

.transcript-label {
  font-weight: bold;
  color: #2c3e50;
  margin-right: 0.5rem;
}

.transcript-text {
  color: #666;
}
</style>

