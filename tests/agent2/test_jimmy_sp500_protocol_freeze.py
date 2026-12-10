import pandas as pd
from src.contributors.jimmy.jimmy_sp500_freeze_finaltest_protocol import freeze_states


def test_unmatured_label_cannot_change_frozen_state():
    cutoff=pd.Timestamp('2020-01-01T00:00:00Z')
    examples=[dict(origin=cutoff-pd.Timedelta(days=100-i),
                   label_available_at=cutoff-pd.Timedelta(days=99-i),x=[i/100],y=(i%3)/100)
              for i in range(60)]
    original,n,_=freeze_states(examples,cutoff)
    examples.append(dict(origin=cutoff-pd.Timedelta(days=1),
                         label_available_at=cutoff+pd.Timedelta(days=1),x=[999],y=999))
    later,m,_=freeze_states(examples,cutoff)
    assert later==original and m==n==60
