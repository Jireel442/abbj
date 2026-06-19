from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    role = forms.ChoiceField(choices=CustomUser.ROLE_CHOICES, required=True)
    code = forms.CharField(max_length=10, required=False, widget=forms.PasswordInput())

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'role')

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        code = cleaned_data.get('code', '').strip()
        
        # Pas de code requis pour les invités
        if role == 'invite':
            return cleaned_data
        
        # Vérifier les codes spécifiques
        if role == 'bureau':
            if code != 'abbj2027':
                raise forms.ValidationError('Code invalide pour le bureau')
            # Vérifier la limite de 6 personnes
            bureau_count = CustomUser.objects.filter(role='bureau').count()
            if bureau_count >= 6:
                raise forms.ValidationError('Le nombre maximal de membres du bureau (6) a été atteint')
                
        elif role == 'mc':
            if code != 'mc2027':
                raise forms.ValidationError('Code invalide pour le MC')
            # Vérifier qu'il n'y a qu'un MC
            mc_count = CustomUser.objects.filter(role='mc').count()
            if mc_count >= 1:
                raise forms.ValidationError('Un MC existe déjà. Le rôle est unique')
                
        elif role == 'membre':
            if code != 'mbr2027':
                raise forms.ValidationError('Code invalide pour les membres')
        
        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        # Le champ code n'est utilisé que pour la validation, pas pour la sauvegarde
        if commit:
            user.save()
        return user